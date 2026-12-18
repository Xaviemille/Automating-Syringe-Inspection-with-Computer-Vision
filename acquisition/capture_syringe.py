import numpy as np
import cv2
import matplotlib.pyplot as plt
import matplotlib.widgets as widgets
import threading
import y2daq
import os
import time
from pypylon import pylon

# CAMERA SETUP
camera = None
camera_ready = False

CAMERA_EXPOSURE_US = 3000
CAMERA_GAIN_DB = 0.0
PIXEL_FORMAT = "BayerRG8"

image_index = 0
MAX_IMAGES = 48

cycle_step = 0

# CREATE RUN FOLDER (handled per run now)
base_dir = "syringe_images"
save_dir = None

def new_run_folder():
    global save_dir, image_index, cycle_step

    run_id = time.strftime("run_%Y%m%d_%H%M%S")
    save_dir = os.path.join(base_dir, run_id)
    os.makedirs(save_dir, exist_ok=True)

    image_index = 0
    cycle_step = 0

    print("New run folder:", save_dir)

def print_camera_state():
    if not camera_ready:
        print("Camera not ready")
        return

    print("\n CAMERA STATE ")

    def safe(attr):
        try:
            return attr.Value
        except:
            return "N/A"

    def safe_unit(attr, unit=""):
        try:
            return f"{attr.Value} {unit}".strip()
        except:
            return "N/A"

    # CORE IMAGE SETTINGS
    print("Exposure (us):", safe(camera.ExposureTime))
    print("Gain (dB):", safe(camera.Gain))
    print("Pixel Format:", safe(camera.PixelFormat))

    # RESOLUTION / ROI 
    print("Resolution:", safe(camera.Width), "x", safe(camera.Height))

    try:
        print("Offset X:", camera.OffsetX.Value)
        print("Offset Y:", camera.OffsetY.Value)
    except:
        print("Offset X/Y: N/A")

    # TRIGGER / ACQUISITION 
    try:
        print("Trigger Mode:", camera.TriggerMode.Value)
        print("Trigger Source:", camera.TriggerSource.Value)
    except:
        print("Trigger: N/A")

    try:
        print("Acquisition Mode:", camera.AcquisitionMode.Value)
    except:
        print("Acquisition Mode: N/A")

    # AUTO MODES (CRITICAL FOR CONSISTENCY) 
    print("Exposure Auto:", safe(camera.ExposureAuto))
    print("Gain Auto:", safe(camera.GainAuto))

    try:
        print("White Balance Auto:", camera.BalanceWhiteAuto.Value)
    except:
        print("White Balance Auto: N/A")

    # TIMING / PERFORMANCE 
    try:
        print("Resulting Frame Rate:", camera.ResultingFrameRate.Value)
    except:
        print("Frame Rate: N/A")

    # SENSOR / DEPTH INFO 
    try:
        print("ADC Bit Depth:", camera.AdcBitDepth.Value)
    except:
        print("ADC Bit Depth: N/A")

    try:
        print("Pixel Size (X/Y):", camera.PixelSize.Value)
    except:
        print("Pixel Size: N/A")

    print("\n")


def init_camera():
    global camera, camera_ready

    tl_factory = pylon.TlFactory.GetInstance()
    devices = tl_factory.EnumerateDevices()

    if len(devices) == 0:
        print("No camera detected (motor only)")
        camera_ready = False
        return

    camera = pylon.InstantCamera(tl_factory.CreateFirstDevice())
    camera.Open()

    if camera.IsGrabbing():
        camera.StopGrabbing()

    # STEP 1: LOAD CAMERA DEFAULT (BASELINE RESET)

    try:
        camera.UserSetSelector.SetValue("Default")
        camera.UserSetLoad.Execute()
        print("Loaded camera default settings")
    except:
        print("Warning: Could not load default UserSet")

    # STEP 2: DISABLE AUTO MODES (IMPORTANT FOR CONSISTENCY)
  
    for f in ["ExposureAuto", "GainAuto", "BalanceWhiteAuto"]:
        try:
            getattr(camera, f).SetValue("Off")
        except:
            pass

    # STEP 3: APPLY HARD-CODED SETTINGS

    try:
        camera.PixelFormat.SetValue(PIXEL_FORMAT)
    except:
        print("Warning: PixelFormat not supported")

    try:
        camera.ExposureTime.SetValue(CAMERA_EXPOSURE_US)
    except:
        print("Warning: ExposureTime not supported")

    try:
        camera.Gain.SetValue(CAMERA_GAIN_DB)
    except:
        print("Warning: Gain not supported")

    # STEP 4: FORCE TRIGGER MODE
    
    camera.TriggerMode.SetValue("On")
    camera.TriggerSource.SetValue("Software")
    camera.TriggerSelector.SetValue("FrameStart")
    camera.AcquisitionMode.SetValue("Continuous")

    camera.StartGrabbing()

    camera_ready = True
    print("Camera ready (custom ML configuration applied)")

    # STEP 5: PRINT FINAL EFFECTIVE SETTINGS

    print_camera_state()


def capture_image(i):
    if not camera_ready:
        return

    camera.ExecuteSoftwareTrigger()
    result = camera.RetrieveResult(1000, pylon.TimeoutHandling_Return)

    if result and result.GrabSucceeded():
        bayer = result.Array
        bgr = cv2.cvtColor(bayer, cv2.COLOR_BayerBG2BGR)
        
        # Apply gamma correction to match Pylon viewer appearance
        # Pylon viewer typically applies gamma ~0.45 (sRGB standard)
        bgr_float = bgr.astype(np.float32) / 255.0
        bgr_gamma = np.power(bgr_float, 0.45)
        bgr_corrected = (bgr_gamma * 255).astype(np.uint8)
        
        cv2.imwrite(
            os.path.join(save_dir, f"img_{i:03d}.png"),
            bgr_corrected,
            [cv2.IMWRITE_PNG_COMPRESSION, 0]
        )
        
    if result:
        result.Release()


start_buggy = False
thread_running = False

d = y2daq.digital()


def move_buggy():
    global start_buggy, image_index, thread_running, cycle_step

    thread_running = True

    while True:

        if image_index >= MAX_IMAGES:
            print("Finished 48 images")
            start_buggy = False
            thread_running = False
            return

        if not start_buggy:
            time.sleep(0.05)
            continue

        if radioHandle.value_selected == 'forward':
            y = np.array([51, 102, 204, 153], dtype=np.uint8)
        else:
            y = np.array([153, 204, 102, 51], dtype=np.uint8)

        d.write(np.unpackbits(y[cycle_step]))
        time.sleep(sliderHandle.val)

        cycle_step = (cycle_step + 1) % 4

        time.sleep(0.05)

        capture_image(image_index)
        print("Captured", image_index)
        image_index += 1

    thread_running = False


def startCallback(event):
    global start_buggy, thread_running

    # If previous run is complete or no folder exists → start new run
    if image_index >= MAX_IMAGES or save_dir is None:
        new_run_folder()

    start_buggy = True

    if not thread_running:
        threading.Thread(target=move_buggy, daemon=True).start()


def stopCallback(event):
    global start_buggy
    start_buggy = False


def closeCallback(event):
    global start_buggy, camera

    start_buggy = False
    d.clear()

    try:
        if camera_ready:
            camera.StopGrabbing()
            camera.Close()
    except:
        pass

    plt.close('all')


# INIT
init_camera()
new_run_folder()

fig = plt.figure(figsize=(4,4))

rax = plt.axes([0.3,0.4,0.4,0.3])
radioHandle = widgets.RadioButtons(rax, ('forward','backward'), active=0)

startax = plt.axes([0.2,0.28,0.25,0.1])
startHandle = widgets.Button(startax,'Start')
startHandle.on_clicked(startCallback)

stopax = plt.axes([0.55,0.28,0.25,0.1])
stopHandle = widgets.Button(stopax,'Stop')
stopHandle.on_clicked(stopCallback)

bax = plt.axes([0.4,0.75,0.2,0.1])
closeHandle = widgets.Button(bax,'Close')
closeHandle.on_clicked(closeCallback)

sax = plt.axes([0.25,0.05,0.5,0.03])
sliderHandle = widgets.Slider(sax, 'Speed', 0.001, 0.1, valinit=0.02)

plt.show()