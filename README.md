# ucsd_robocar_nav_pkg 

<div>

## Table of Contents

  - [**Enable X11 forwarding**](#7-enable-x11-forwarding)
  - [**Work Flow To Use This Repository**](#work-flow-to-use-this-repository)
  - [**Config**](#config)
    - [car_config](#car_config)
    - [pkg_locations_manufacture](#pkg_locations_manufacture)
    - [pkg_locations_ucsd](#pkg_locations_ucsd)
    - [ros_racer_calibration](#ros_racer_calibration)
  - [**Nodes**](#nodes)
    - [lane_detection_node](#lane_detection_node)
    - [lane_guidance_node](#lane_guidance_node)
    - [calibration_node](#calibration_node)
  - [**Topics**](#topics)
    - [steering](#steering)
    - [throttle](#throttle)
    - [camera](#camera)
    - [centroid](#centroid)
  - [**Launch**](#launch)
    - [all components](#all_components_launch_py)
    - [camera navigation calibration](#camera-navigation-calibration-launch)
    - [camera navigation](#camera_nav_launch_py)
  - [**Tools**](#tools)
    - [ROS1&2 Guide Books](#ros12-guide-books)
  - [**Troubleshooting**](#troubleshooting)
    - [Camera not working](#camera-not-working)
    - [Throttle and steering not working](#throttle-and-steering-not-working)
  - [**Demonstration videos**](#demonstration-videos)
    - [Lane detection example with yellow filter](#lane-detection-example-with-yellow-filter)
    - [Blue color detection](#blue-color-detection)
    - [Yellow color detection and line width specification](#yellow-color-detection-and-line-width-specification)
    - [Throttle and steering](#throttle-and-steering)
    - [Manipulating image dimensions](#manipulating-image-dimensions)


## **Enable X11 forwarding**

Associated file: **x11_forwarding_steps.txt**

Some jetsons may not have this enabled, so if needed please read the steps in this file to setup X11 forwarding

<div align="center">

## **Work Flow To Use This Repository**

</div>

1. Pull docker image <a href="https://hub.docker.com/repository/docker/djnighti/ucsd_robo_car_simple_ros" >here</a> for this repo that contains this repo and all its dependecies for plug-n-play use. This link provides neccessary instructions for running the docker container.


2. Calibrate the camera, throttle and steering values using the [calibration_node](#calibration_node)

`ros2 launch ucsd_robocar_navigation_pkg camera_nav_calibration.launch.py`

3. Launch [camera navigation](#camera_nav_launch_py)

`ros2 launch ucsd_robocar_navigation_pkg camera_nav.launch.py`

4. Tune parameters in step 2 until desired behavior is achieved

<div align="center">

## Config

</div>

### **car_config**

Associated file: **car_config.yaml**

This file contains a list of all the components (sensors/actuators) available for ucsd_robocar framework and acts as a "switch" (1:true, 0:false) to activate the corresponding nodes in this navigation package.


ex. **car_config.yaml**
```
sick: 1
livox: 0
bpearl: 0
rp_lidar: 0
ld06: 0
artemis: 1
ublox: 1
vesc: 1
adafruit: 0
esp32: 0
stm32: 0
bldc_sensor: 1 
bldc_no_sensor: 0 
```

This config corresponds to the following nodes being activated:
- sick
- artemis
- ublox
- vesc
- bldc_sensor


### **pkg_locations_manufacture**

Associated file: **pkg_locations_manufacture.yaml**

### **pkg_locations_ucsd**

Associated file: **pkg_locations_ucsd.yaml**

This file contains a list of all corresponding packages, launch files, sensor type, and desired published topics for all the components (sensors/actuators) available for ucsd_robocar framework. The only parameter that should be changed (if needed) is the ['topics_published'] arguement to suit the needs of the specific problem.

This file is formatted the way it is because it is used to create a dynmically built launch file (more details in the [**all components**](#all_components_launch_py) launch file).

ex. **pkg_locations_ucsd.yaml**
```
# 
# param: ['package', 'launch_file', 'sensor_type', ['topics_published']]
#

# Lidars
sick : ['ucsd_robocar_sensor_pkg', 'lidar_sicktim.launch.py','lidar', ['sick/scan']]
livox : ['ucsd_robocar_sensor_pkg','lidar_livox.launch.py','lidar', ['livox/scan']]
bpearl : ['ucsd_robocar_sensor_pkg','lidar_bpearl.launch.py','lidar', ['bpearl/scan']]
rp_lidar : ['ucsd_robocar_sensor_pkg', 'lidar_rp.launch.py','lidar', ['rp/scan']]
ld06 : ['ucsd_robocar_sensor_pkg','lidar_ld06.launch.py','lidar', ['ld06/scan']]

# IMU
artemis: ['ucsd_robocar_sensor_pkg', 'razor-pub.launch', 'imu', ['imu']]

# GPS
ublox: ['ucsd_robocar_sensor_pkg', 'ublox.launch.py', 'gps',['gps_topic_name']]

# Cameras
intel455: ['ucsd_robocar_sensor_pkg', 'camera_intel455.launch.py', 'camera', ['/camera/color/image_raw', '/camera/depth/image_rect_raw', '/camera/aligned_depth_to_color/color/points']]

# Actuators
vesc: ['ucsd_robocar_actuator_pkg', 'vesc.launch.py','motor', ['/steering', '/throttle']]
adafruit: ['ucsd_robocar_actuator_pkg', 'adafruit.launch.py','motor', ['/steering', '/throttle']]
esp32: ['ucsd_robocar_actuator_pkg', 'esp32.launch.py','motor', ['/steering', '/throttle']]
stm32: ['ucsd_robocar_actuator_pkg', 'stm32.launch.py','motor', ['/steering', '/throttle']]

```

### **ros_racer_calibration**

Associated file: **ros_racer_calibration.yaml**


<div align="center">

## Nodes

</div>


### **lane_detection_node**

Associated file: **lane_detection.py**

Associated Topics:
- Subscribes to the [**camera**](#camera) topic
- Publishes to the [**centroid**](#centroid) topic

This node subscribes from the [**camera**](#camera) topic and uses opencv to identify line
information from the image, and publish the information of the lines centroid to the [**centroid**](#centroid). 

The color scheme is defined as follows:

- 2 contours : green bounding boxes and a blue average centroid
- 1 contour : green bounding box with a single red centroid

Below show the image post processing techniques, cv2 methods and the logic applied respectively.

<div align="center">
  <img src="filtering_process.png">
  <img src="applying_methods.png">
  <img src="applying_logic.png">
</div>

### **lane_guidance_node**

Associated file: **lane_guidance.py**

Associated Topics:
- Subscribes to the [**centroid**](#centroid) topic
- Publishes to the [**steering**](#steering) and [**throttle**](#throttle) topics

This node subscribes to the centroid topic, calculates the throttle and steering
based on the centroid value, and then publish them to their corresponding topics.
Throttle is based on error threshold specified in the [**camera navigation calibration**](#camera-navigation-calibration-launch)

| Error Threshold State| Throttle Response |
| ------ | ------ |
| error < error_threshold | car goes **faster** |
| error > error_threshold | car goes **slower** |

Steering is based on a proportional controller and the error threshold by calculating the error between the centroid (found in [**lane_detection_node**](#lane_detection_node)) and the heading of the car. 

| Error Threshold State| Steering Response |
| ------ | ------ |
| error < error_threshold | car steers **straight** |
| error > error_threshold | car steers **toward error** |

### **calibration_node**

Associated file: **calibration_node.py**

Associated Topics:
- Subscribes to the [**centroid**](#centroid) topic
- Publishes to the [**steering**](#steering) and [**throttle**](#throttle) topics


**These values are saved automatically to a configuration file, so just press** `control-c` **when the car is calibrated.**

Calibrate the camera, throttle and steering in this node by using the sliders to find:
- the right color filter 
- desired image dimmensions
- throttle values for both the optimal condtion (error = 0) and the non optimal condtion (error !=0) AKA go fast when error=0 and go slow if error !=0
- steering sensitivty change the Kp value to adjust the steering sensitivty. A value too high or low can make the car go unstable (oscillations in the cars trajectory)

| Kp value | Steering Response |
| ------ | ------ |
| as Kp --> 1 | steering more responsive |
| as Kp --> 0 | steering less responsive |


| Property   | Info |
| ----------  | --------------------- |
| lowH, highH | Setting low and high values for Hue  | 
| lowS, highS | Setting low and high values for Saturation | 
| lowV, highV | Setting low and high values for Value | 
| Inverted_filter | Specify to create an inverted color tracker | 
| min_width, max_width | Specify the width range of the line to be detected  | 
| number_of_lines | Specify the number of lines to be detected  | 
| error_threshold | Specify the acceptable error the robot will consider as approximately "no error" | 
| frame_width | Specify the width of image frame (horizontal cropping) | 
| rows_to_watch | Specify the number of rows (in pixels) to watch (vertical cropping) | 
| rows_offset | Specify the offset of the rows to watch (vertical pan) | 
| Steering_sensitivity | Specify the proportional gain of the steering | 
| Steering_value | Specify the steering value | 
| Throttle_mode | Toggle this slider at the end of calibration to the following 3 modes. |
| Throttle_mode 0 | zero_throttle_mode (find value where car does not move) 
| Throttle_mode 1 | zero_error_throttle_mode (find value for car to move when there is **no error** in steering)
| Throttle_mode 2 | error_throttle_mode(find value for car to move when there is **some error** in steering)| 
| Throttle_value | Specify the throttle value to be set in each of the throttle modes| 

More morphological transfromations and examples can be found <a href="https://docs.opencv.org/3.4/db/df6/tutorial_erosion_dilatation.html" >here</a> and <a href="https://docs.opencv.org/master/d9/d61/tutorial_py_morphological_ops.html" >here</a>

<div align="center">

## Topics

</div>

### **throttle** 
| Name       | Msg Type              | Info                                                       |
| ---------- | --------------------- | ---------------------------------------------------------- |
| /throttle   | std_msgs.msg.Float32  | Float value from -1 to 1 for controlling throttle          |

#### **steering**
| Name       | Msg Type              | Info                                                       |
| ---------- | --------------------- | ---------------------------------------------------------- |
| /steering   | std_msgs.msg.Float32  | Float value from -1 to 1 for controlling steering          |

#### **camera**
| Name       | Msg Type              | Info                                                       |
| ---------- | --------------------- | ---------------------------------------------------------- |
| /camera/color/image_raw | sensor_msgs.msg.Image | Image last read from USB camera image                      |

#### **centroid**
| Name       | Msg Type              | Info                                                       |
| ---------- | --------------------- | ---------------------------------------------------------- |
| /centroid   | std_msgs.msg.Float32  | Float value for that represents the error of the x coordinate of centroid in camera image space|

<div align="center">

## Launch

</div>


#### **all components**

Associated file: **all_components.launch.py**

This file will launch all the sensors and actuators specified in [**car_config**](#car_config)

`ros2 launch ucsd_robocar_navigation_pkg all_components.launch.py`

#### **camera navigation calibration**

Associated file: **ros_racer_calibration_launch.launch**

This file will launch [**calibration_node**](#calibration_node) and [**all components**](#all_components_launch_py)

`ros2 launch ucsd_robocar_navigation_pkg camera_nav_calibration.launch.py`

#### **camera navigation**

Associated file: **ros_racer_calibration_launch.launch**

This file will launch [**all components**](#all_components_launch_py), [**lane_detection_node**](#lane_detection_node), [**lane_guidance_node**](#lane_guidance_node) and load the parameters determined using the [calibration_node](#calibration_node)

**Before launching, please calibrate the robot first while on the stand!**

`ros2 launch ucsd_robocar_navigation_pkg camera_nav.launch.py`

<div align="center">

## Tools 

</div>

#### ROS1&2 Guide Books

For help with using ROS in the terminal and in console scripts, check out these google docs below to see tables of ROS commands and plenty of examples of using ROS in console scripts.

- <a href="https://docs.google.com/document/d/1u7XS7B-Rl_emK3kVKEfc0MxHtwXGYHf5HfLlnX8Ydiw/edit?usp=sharing" >ROS1</a>
- <a href="https://docs.google.com/document/d/1DJgVLnu_vN-IXKD3QrQVF3W-JC6RiQPVugHeFAioB58/edit?usp=sharing" >ROS2</a>


<div align="center">

## Troubleshooting

</div>

#### **Camera not working** 

If while running [**calibration_node**](#calibration_node),[**camera navigation calibration**](#camera-navigation-calibration-launch) or [**camera navigation**](#camera_nav_launch_py) and if the cv2 windows do not open, then follow the procedure below to potentially resolve the issue.

1. Make sure camera is plugged in all the way into its USB socket
1. verify x-11 forwarding was setup `xclock` should result in an analog clocking popping up
1. See if image feed is coming through in another application like cheese. (Enter `cheese` into terminal window)
1. Check to see if the camera topic is publishing data `ros2 topic echo /camera/color/image_raw`
1. Restart ROS2 daemon  `ros2 daemon stop` then `ros2 daemon start`
1. Reboot if none of the above worked and try again `sudo reboot now`

If the camera is still not working after trying the procedure above, then it could be a hardware issue. (Did the car crash?)

#### **Throttle and steering not working** 

If while running [**calibration_node**](#calibration_node),[**camera navigation calibration**](#camera-navigation-calibration-launch) or [**camera navigation**](#camera_nav_launch_py) and the throttle and/or steering are unresponsive, then follow the procedure below to potentially resolve the issue.

1. Make sure ESC is turned on
1. Make sure battery is plugged in
1. Make sure battery has a charge
1. Make sure servo and ESC wires are plugged into the pwm board into the correct channels correctly
1. Check to see if the steering and throttle topics are publishing data `ros2 topic echo /steering` and `ros2 topic echo /throttle`
1. Verify that the throttle values found in [**calibration_node**](#calibration_node) were loaded properly when running [**camera navigation**](#camera_nav_launch_py) (Values will be printed to the terminal first when running the launch file) 
1. Restart ROS2 daemon  `ros2 daemon stop` then `ros2 daemon start`
1. Reboot if none of the above worked and try again `sudo reboot now`

If the Throttle and steering are still not working after trying the procedure above, then it could be a hardware issue. (Did the car crash?)


<div align="center">

## **Demonstration videos** 

</div>

<div align="center">

#### Lane detection example with yellow filter

[![lane detection example with yellow filter](https://j.gifs.com/6WRqXN.gif)](https://youtu.be/f4VrncQ7HU)

</div>

<div align="center">

#### Number of lines to detect
[![Number of lines to detect](https://j.gifs.com/qQ7Lvk.gif)](https://youtu.be/5AVL68BTD0U)

</div>

<div align="center">

#### Error threshold
[![Error threshold](https://j.gifs.com/k28Xmv.gif)](https://youtu.be/ied1TDvpDK4)

</div>

<div align="center">

#### Blue color detection

[![Blue color detection](https://j.gifs.com/PjZoj6.gif)](https://youtu.be/c9rkRHGGea0)

</div>

<div align="center">

#### Yellow color detection and line width specification

[![Yellow color detection and line width specification](https://j.gifs.com/BrLJro.gif)](https://youtu.be/l2Ngtd461DY)

</div>

<div align="center">

#### Throttle and steering

[![Throttle and steering](https://j.gifs.com/362n6p.gif)](https://youtu.be/lhYzs5v6jtI)

</div>

<div align="center">

#### Manipulating image dimensions

[![Manipulating image dimensions](https://j.gifs.com/lR5oR1.gif)](https://youtu.be/_DhG6dduYPs)

</div>

