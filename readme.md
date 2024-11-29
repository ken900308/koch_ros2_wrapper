# Koch 
## Setup 
### 0.Check the motor setup is complete
You need to check the dynamixel motor ID and baud rate is correctly setup.  
For hardware setup, you can check [koch_setup](https://github.com/hrc-pme/lerobot/blob/main/examples/7_get_started_with_real_robot.md) here.  
### 1.set usb port to custom /ttyXXX instead of /ttyACMX
Custom symlink for your USB device in the /dev directory, using udev rules. This allows the device to always appear with a unique name (e.g., /dev/tty_changeme) whenever it is connected. Here’s how to set it up:

1. Identify the Device Information: Plug in your USB device and run:
```
udevadm info -a -n /dev/ttyACM0
```
Look for attributes such as idVendor and idProduct, or other unique identifiers like serial if available. These can help create a specific rule for your device.

2. Create a udev Rule: Open (or create) a new file for your custom rule:
```
sudo vim /etc/udev/rules.d/99-koch-arm.rules

```
3. Add a rule based on the attributes you found. For example:
```
SUBSYSTEM=="tty", ATTRS{idVendor}=="1234", ATTRS{idProduct}=="5678", ATTRS{serial}=="12345678", SYMLINK+="tty_changeme"
# Replace 1234, 5678 and 12345678 with your device’s "idVendor", "idProduct" and "serial" values. This will create a symlink /dev/tty_changeme whenever the device is connected.
```

4. Reload udev Rules and Test: After saving the rule file, reload the udev rules:
```
sudo udevadm control --reload-rules
sudo udevadm trigger
```

5. Now, when you reconnect the device, /dev/tty_changeme should appear alongside /dev/ttyACM0.
```
ls /dev/
```

### 2.Check arm setup yaml file
Check the yaml file for correct setting of arm you arm using (single leader/follower arm or leader_follower arm)  
E.g. In config/single_leader_follower.yaml
```
leader_arms: # Define the arm is leader or follower
  - name: "left_leader" # name of the arm -> this will be the prefix of ros topic
    port: "/dev/ttykoch_left_leader" # tty port of the arm (you need to do 1. to make custom port for the arm first)
    motors: # motor setup of the arm
      shoulder_pan: [1, "xl330-m077"]
      shoulder_lift: [2, "xl330-m077"]
      elbow_flex: [3, "xl330-m077"]
      wrist_flex: [4, "xl330-m077"]
      wrist_roll: [5, "xl330-m077"]
      gripper: [6, "xl330-m077"]
follower_arm:
  - name: "left_follower"
    port: "/dev/ttykoch_left_follower"
    motors:
      shoulder_pan: [1, "xl430-w250"]
      shoulder_lift: [2, "xl430-w250"]
      elbow_flex: [3, "xl330-m288"]
      wrist_flex: [4, "xl330-m288"]
      wrist_roll: [5, "xl330-m288"]
      gripper: [6, "xl330-m288"]
```
### 3.Calibration arm 
You need to ros2 run for calibration when using different arm & seting (for the first time use)
```
ros2 run koch_ros2_wrapper koch_calibration --ros-args -p config_file:="/path/to/your_custom_config.yaml"
```
The calibration file will locate in ~/koch_robot_arm/calibration

## Reminder
1. For ROS2 every file will build with an execution link, you must do "$ colcon build" under ~/koch_robot_arm/ros2_ws after you do any modification of any file under the rospackage.
2. You need to load the parameter of the workspace with "$source $HOME/koch_robot_arm/ros2_ws/install/local_setup.bash" or "$source $HOME/koch_robot_arm/envirinment.sh" before you use the ros2 command.
3. All the function are in ros2 docker please use run.sh turn on docker first.

## How to Run 
Now here are three different setup (single_leader / single_follower / single_leader_follower) you can try.  
Make sure you have run the calibration for different yaml setup before you running the how to run.
### Setup 1: Single Leader
For single leader, you can see the joint state topic shows the motor position of the leader arm.  
#### Terminal 1:
```
# source environment.sh
# ros2 run koch_ros2_wrapper koch_leader_control --ros-args -p config_file:="/home/hrc/koch_robot_arm/ros2_ws/src/koch_ros2_wrapper/config/single_leader.yaml"
```
Remember to change single_leader.yaml to your own yaml file name.  
#### Terminal2:
```
# source environment.sh
# ros2 topic list # you will see topic like /left_leader/joint_states
# ros2 topic echo /left_leader/joint_states 
```
Move the leader arm you can see the value is changing.

### Setup2: Single Follower
For single follower, 2 topic will show up (one for robot current joint state, another for the goal motor joint position),and a rosservice will move the arm to zero position.  
#### Terminal 1:
```
# source environment.sh
# ros2 run koch_ros2_wrapper koch_follower_control --ros-args -p config_file:="/home/hrc/koch_robot_arm/ros2_ws/src/koch_ros2_wrapper/config/single_follower.yaml"
```
Remember to change single_follower.yaml to your own yaml file name.  
#### Terminal2:
```
# source environment.sh
# ros2 topic list # you will see topic like /left_follower/joint_states and /left_follower/joint_states_control
# ros2 topic echo /left_follower/joint_states
```
Because the follower arm is locked by torque, so the value won't change largely.   
#### Terminal3: call service to set the arm to zero positions.
```
# source environment.sh
# ros2 service call ros2 service call /left_follower_reset_position_to_zero std_srvs/srv/Trigger 
```
You will see the arm will move to the zero position quickly.

### Setup3: Single Leader Follower
For single leader follower, you can use the leader arm to control follower arm via ros message.  
#### Terminal1: 
```
# source environment.sh
# ros2 run koch_ros2_wrapper koch_leader_follower --ros-args -p config_file:="/home/hrc/koch_robot_arm/ros2_ws/src/koch_ros2_wrapper/config/single_leader_follower.yaml"
```
#### Terminal2:
```
# source environment.sh
# ros2 run topic_tools relay /left_leader/joint_states /left_follower/joint_states_control
```
Topic relay will send the message of /left_leader/joint_states to /left_follower/joint_states_control  
Then you can move the leader to control the follower