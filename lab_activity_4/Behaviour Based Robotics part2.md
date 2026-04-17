# Behaviour Based Robotics Part2

## Fusion

Process of combining multiple possible behaviours into a single behaviour for the robot

- Difficult task
- Some behaviours could be incompatible: how to combine them?
    - Many different ways to achieve fusion
- Some implementations:
    - Simple direct combination of output signals into the actuators, e.g., by summing
    - Use of mathematical functions for combining signals
    - Using fuzzy logic

Examples: Motor schemas (Arbib, Arkin), Extended Braitenberg architecture, Process description language (Steels), Potential fields

Motor schemas

## Motor schemas

- Concurrent and distributed model of computation
- Schemas provide a set of behavioural primitives by which more complex behaviours can be constructed
- Behavioural responses are represented by vectors
- Vectors are defined by means of potential fields
- Coordination is achieved through vector additions
- No predefined hierarchy exists for coordination
- Each behaviour can contribute in varying degrees to the robot’s overall response

## Schema-based behaviour

- A motor schema is composed of a perceptual schema, which provides the environmental information specific for that particular behaviour
- Each motor schema produces an action vector, consisting of both magnitude and orientation components, that defines the way the robot should move in response to the perceived stimuli
- Different motor schemas may exist, such as move-ahead, move-to-goal and avoid-obstacle

## Observations

Even if the description of motor schemas is provided in terms of motors, therefore in reference to movements of the robot, the approach can be generalised to any kind of actuators

When wheel motors are concerned, the questions arises as to how to use the resulting vector (sum of all the individual vectors) to maneuver the motors and achieve the desired behaviour for the robot. A vector can be used directly on a robot controlled with a roto-transational model. If the robot is controlled by means of a different model (e.g. differential steering), a conversion is needed from the roto-transational model

## High-level view



Perception-action schema relationship



## Potential fields

- Motor actions are represented as a potential fields
- Vectors represent a force of some sort
- Perceivable objects exert a force field in the surrounding space (like an electric field)
- The robot can be thought of as a particle that has entered the field

## Basic potential fields

(a) Uniform

The robot feels the same force, no matter where it is. Usually used to capture the behaviour: ‘go in direction d’



(b) Perpendicular

The field is directed away from a surface, such as a wall. A perpendicular field can be pointed towards an object as well



(c) Attractive

Represents a taxis or a tropism, i.e., a case in which the robot is attracted to an object or a goal. Note that arrows has decreasing length as they get closer to the object



(d) Repulsive

Opposite to the attractive field. Note that arrows get shorter as they move away from the object



(e) Tangential

Tangent around an object, i.e., perpendicular to radial lines. The field can spin either clockwise or counterclockwise. Useful for directing the robot around an obstacle, or having a robot investigate something



## Programming a single potential field

- Fields are ego-centric to the robot, as they are computed on the basis of the robot’s perception
- Although for the sake of reading all the field is often depicted, only a single vector needs to be computed at the robot’s location
- The robot computes the effect of the potential field at every update

Example 1: move in a given direction

Vangle = specified compass direction Vlength = fixed value

Example 2: random movements

Vangle = random direction changed every k steps Vlength = fixed value k is a parameter of the MS. Note that it requires to count the number of steps

Example 3: repulsive field in the case of a robot with a single range sensor facing forward

Vangle = −π D−d  Vlength = D , for d ≤ D 0 , for d > D Where D is the maximum range of the field’s effect

## The role of perceptual schemas

- The robot “makes sense” of the world by means of PSs
- We can have one PS per sensor, or we can produce one PS combining more sensor readings (also involving sensors of different kind)
- As designers of robot behaviour, we encapsulate in a PS the relevant information for a given MS

Example: the task

The robot has to reach a goal avoiding obstacles



Example: the potential fields



(a) Repulsive field of the obstacle

(b) Attractive field of the goal

(c) Combined potential field

Example: the path taken by the robot



## Points of concern

- Potential fields treat the robot as if it were a particle that could change velocity and direction instantaneously. This isn’t true in general for real robots
- Fields might sum to 0. If the magnitude is 0 the robot stops and doesn’t move. This is called the local minima problem: in general, the resulting potential field may have minimua that trap the robot
- Possible ways for overcoming the local minima issue: noise, constant fields to produce drifts, use history to detect situations in which the robot is stuck

## Robot kinematic model

- Vlength and Vangle represent the magnitude and the orientation of the vector representing the move to be applied to the robot
- If the kinematic model of the robot is in the form of translational and angular velocities, then Vlength and Vangle can be used directly to set the robot’s actuators
- This model is of course quite abstract and usually the actuators are controlled with a different model (e.g., the differential model)

Translational-angular vs. differential model

- v : translational velocity, ω: angular velocity
- vl , vr : linear left and right wheel velocities
- L: distance between the two wheels
    
    vl 1 −L/2 v = vr 1 L/2 ω
    
    v 1/2 1/2 vl = ω −1/L 1/L vr
    

## Schema-based coordination

- Schemas are combined by summing their respective vectors
- Weights and parameters can be added —and also tuned by means of a learning algorithm
- Advantages:
    - Modular approach
    - The designer has only to define the specific motor schema/potential field

Disadvantages:

- Local minima in global potential field might the robot get trapped
- Often parameter calibration is crucial