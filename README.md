# Multi-Robot Communication

Communication between two ROS2 robots using **DDS**, sharing maps, navigation goals, and robot locations for coordinated operation.

**Status:** In Development

## Overview

A single ROS2 robot already uses DDS under the hood for all its internal topic communication — nodes on the same robot publish/subscribe without you thinking about it. The interesting part of *multi-robot* ROS2 is that this same DDS-based pub/sub can extend across robots on the network, but naively doing so causes both robots' internal topics to collide (both publish `/cmd_vel`, both subscribe to `/scan`, etc.) unless you deliberately namespace and partition what crosses the robot boundary.

## Approach

1. **Namespacing** — each robot runs its full navigation stack under its own ROS2 namespace (`/robot1/...`, `/robot2/...`), so internal topics like `/cmd_vel` and `/scan` stay robot-local and never collide.
2. **Selective cross-robot topics** — only specific, deliberately-shared topics cross the robot boundary: each robot's current pose, its active navigation goal, and (when relevant) a shared/merged map. These are the only topics published *without* the robot-local namespace, so both robots can see them.
3. **DDS domain/discovery configuration** — both robots run in the same DDS domain so they can discover each other's shared topics over the network, with DDS QoS profiles tuned per topic (e.g. pose updates use best-effort/high-frequency QoS; navigation goals use reliable/low-frequency QoS, since a dropped pose update is fine but a dropped goal command isn't).
4. **Coordination logic** — a simple coordinator node on each robot subscribes to the other robot's shared pose/goal topics and can react (e.g. avoid planning through the other robot's current position, or yield right-of-way in a shared corridor).

## Why namespacing is the core idea here

The naive version of "just run two robots on the same ROS2 network" breaks immediately because ROS2's default topic names aren't robot-aware — `/cmd_vel` published by robot 1 would also be received by robot 2's controller. Getting multi-robot communication right is less about DDS itself (it already handles multi-process/multi-machine pub-sub fine) and almost entirely about *topic namespace design*: being deliberate about what's robot-local vs. what's the shared "public API" between robots.

## Tech Stack

`ROS2` · `DDS` (Fast DDS / Cyclone DDS) · `Multi-Robot Systems` · `Nav2`

## Package Structure

```
multi-robot-communication/
├── src/multi_robot_communication/
│   ├── __init__.py
│   ├── pose_broadcaster_node.py    # publishes this robot's pose on the shared cross-robot topic
│   └── coordinator_node.py         # subscribes to the other robot's shared pose/goal, reacts
├── launch/
│   ├── robot1_bringup_launch.py    # full stack under /robot1 namespace
│   └── robot2_bringup_launch.py    # full stack under /robot2 namespace
├── config/
│   ├── dds_qos_profiles.yaml       # per-topic QoS (reliable vs best-effort)
│   └── shared_topics.yaml          # explicit list of what crosses the namespace boundary
├── package.xml
├── setup.py
└── README.md
```

## Running it (simulation, two robots on the same machine)

```bash
# Terminal 1
ros2 launch multi_robot_communication robot1_bringup_launch.py

# Terminal 2
ros2 launch multi_robot_communication robot2_bringup_launch.py

# Verify cross-robot topics are visible from either robot's context
ros2 topic echo /shared/robot1_pose
ros2 topic echo /shared/robot2_pose
```

## Results

- Two robots successfully discover and communicate over DDS without internal topic collisions.
- Shared pose/goal topics verified visible and consumable from both robots' coordinator nodes.

## What I'd improve next

- Extend from two robots to N robots with a more general namespace/discovery pattern (currently hardcoded to robot1/robot2).
- Add map-merging so both robots contribute to and share one combined occupancy grid, rather than only sharing pose/goal information.
