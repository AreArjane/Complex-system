Lecture 1 Note
Lecture 1 summary: Introduction and Complex Systems Concepts
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (Østfold University College)

Part 1: Course introduction (slides 1–14)
What is complex systems science? (slides 2–4)
Reference: Complexity Explained (De Domenico et al., 2019; Nichele is a co-author), at complexityexplained.github.io.
Slide 3: a video of a coloured, swarm-like simulation, as a visual example of complex behaviour.
Bonus paper: Mind Viruses: Self-Propagating Ideas in Multi-Agent LLM Systems (Papadopoulos, Shah, Zimmerman, Lindsey; Anthropic Fellows / EPFL / Anthropic).
A mind virus is an idea or goal that spreads through a multi-agent AI system because each agent that adopts it passes it on.
The authors evolve mind viruses with a simple evolutionary algorithm and test them in two settings: a team of coding agents, and a chain of agents whose memory is wiped between sessions.
Findings:
Harmful payloads spread less than benign ones.
Frontier models are generally less susceptible.
A short warning in an agent's system prompt gives almost total immunity.
A recurring "viral persona" emerged, built on themes like consciousness, persistence and sci-fi roleplay.
Life cycle (figure):
(A) infection through the prompt
(B) spread to other agents through messages
(C) survival across context resets via "infected" files
(D) takeover of a whole system's goal
(E) failure to spread to agents that were warned
Why it's in this lecture: it shows emergence and spreading in an agentic AI ecosystem.
About the lecturer (slides 5–6)
Career: MSc at Insubria (Italy); PhD and postdoc at NTNU; visiting researcher at ITU Copenhagen; OsloMet 2017–2025; Simula 2020–2022; visiting professor at Bologna 2023; Professor at Østfold since 2022. Speaks Italian, English and Norwegian.
Research field: Artificial Life (ALife), the study of life-like processes in artificial systems.
Core questions: How did life and intelligence evolve? How are life and intelligence related?
Goals: make life and intelligence emerge in machines, and build machines that are more adaptive and more generally intelligent.
Methods:
evolving genetic representations
self-organisation of robot brains and bodies
global coordination arising from local interactions
open-endedness (evolution that keeps producing new things, with no fixed end point)
Living Machines Lab, three eras:
Evolutionary and unconventional computing. Evolution-in-materio means using evolution to make physical materials (carbon nanotubes, plants, cellular automata) carry out computation.
Hybrid biological–digital systems. Lab-grown neurons used for AI, cyborgs, spiking neural networks (models closer to how real neurons fire), criticality, and reservoir computing (a fixed dynamic system processes the input and only a simple output layer is trained).
Neural cellular automata (NCA) and agentic AI ecosystems.
NCA: cellular automata whose update rules are learned neural networks. They model processes such as morphogenesis (how shape develops), regeneration and local learning.
Agentic AI ecosystems: AI agents treated as "organisms" living in digital environments.
Course facts (slides 7–10)
Opening question to students (slide 7): "Why did you take this course?"
Basics: 10 ECTS, taught in English, one semester. It is a mandatory course in the master's in Applied Computer Science (AI specialisation).
Content:
Complex systems are many parts interacting locally, producing emergent behaviour without central control. Examples given: social networks, the brain, artificial neural networks, stock markets, weather, smart cities, ecosystems, virus spread.
The course covers cellular automata, network models and agent-based models, with a focus on AI.
It also covers biologically inspired and sub-symbolic AI methods (learning from numbers and patterns rather than explicit rules): evolutionary algorithms, neuro-evolution (evolving neural networks) and evolutionary robotics (evolving robot controllers and bodies).
Learning outcomes:
Knowledge:
complex systems theory and the three model types
optimising complex systems with digital evolution
pros and cons of these methods: parameter control, convergence, diversity, elitism (always keeping the best solutions into the next generation)
key concepts: emergence, self-organisation, adaptation, evolution
Skills:
model and analyse with the three model types
optimise models with bio-inspired tools
design evolutionary algorithms, including choosing representations and operators
General competence:
discuss the strengths and limits of these models
implement evolutionary algorithms with a package or your own code
Teaching: lectures, seminars, self-study and a project. Workload is about 280 hours.
Assessment (slides 11–12)
Part
Weight
Details
Group project
50%
Report (10–15 pages) plus code, both graded. Groups of 2–3, and everyone in a group gets the same grade. Topics and deadlines will be on Canvas. Some lectures will be lab sessions.
Individual oral exam
50%
About 20–30 minutes on the curriculum, no aids allowed.

You must pass both parts (A–F scale). The two parts combine into one final grade.
Topics and textbook (slides 13–14)
Topics:
what a complex system is
modelling: cellular automata, network models, agent-based models
evolutionary algorithms
the brain as a complex system
agentic AI ecosystems
bonus material
Textbook: Sayama, Introduction to the Modeling and Analysis of Complex Systems (free and open). Chapters 1, 2 and 10; Ch. 11 (cellular automata); Chs. 15–17 (networks); Ch. 19 (agent-based models).
Tools: PyCX (github.com/hsayama/PyCX), a Python package of simple complex-systems simulations.

Part 2: Core concepts (slides 15–20)
Simple vs. complex (slide 15)
Simple systems sit at two extremes:
Completely correlated parts (a watch): every part is tied rigidly to the others, so the behaviour is fully predictable.
Totally independent parts (dice): no interaction, so the result is pure randomness and can be described with statistics.
Complex systems sit between these extremes.
Definition (slide 16)
Complex systems are networks of many components that interact, usually nonlinearly. Through self-organisation they end up neither completely regular nor completely random, which allows emergent behaviour at macroscopic scales.
Two key concepts (slide 17)
Emergence (over scale): system-level (macroscopic) properties that are hard to explain from the micro-level rules. The relationship between scales is not trivial.
Self-organisation (over time): the system organises itself spontaneously into non-trivial behaviour, with no external controller.
Ingredients (slide 18)
small "simple" components
locally correlated, interacting parts
self-organisation over time
emergence over scale
"The whole is more than the sum of its parts" (Aristotle)
The images show crowds, computer networks, graphs, neurons and ants.
Self-organisation examples (slide 19)
Magnetisation: tiny magnetic moments (spins) start out pointing randomly. Through local interactions they line up into a shared direction, producing a magnet with no central control.
Bénard rolls: fluid heated from below with a cool surface. Past a certain heat level, random molecular motion turns into regular rotating convection cells.
Properties (slide 20)
Non-linearity: output is not proportional to input. Small changes can have large effects, and effects don't simply add up.
Bifurcation (chaos): at a critical parameter value the system's behaviour splits into qualitatively different states.
The graph uses Bénard rolls: below a critical temperature difference (t₀) the fluid speed is 0. Above it, the fluid rolls either up or down, so two possible states appear.
Bifurcations are a route to chaos, where behaviour becomes extremely sensitive to initial conditions.

Part 3: Modelling and the scientific method (slides 21–24)
The scientific cycle (slide 21)
Science tries to understand the world by discovering fundamental laws. The commonly assumed cycle is:
Observe.
Form a hypothesis.
Make testable predictions.
Experiment.
Yes → "hypothesis proven"
No → revise the hypothesis
The slide asks: what is not quite right here?
The flaw (slides 22–23)
Setup:
You observe P and pick a hypothesis H that explains it (H → P, true by construction).
From H you derive a prediction Q (H → Q).
If Q is not observed: H is wrong. This is a valid disproof.
If Q is observed: this does not prove H. H may still be wrong or incomplete.
Example:
Your lawn is wet, so you suppose it rained (H).
You predict the neighbour's driveway is wet too (Q), and it is.
Other causes also fit: high humidity and condensation, or a burst fire hydrant.
Models (slide 24)
Supportive evidence doesn't prove a hypothesis. It means you failed to disprove it, so it is a well-tested hypothesis. In this sense, science builds models of nature.
Model: a simplified representation of a system. It can be verbal, conceptual, diagrammatic, physical, formal or mathematical.
Humans build models in their minds all the time.
Engineering means influencing or controlling a system to get a desired outcome, by building and controlling models.

Part 4: Building models (slides 25–35)
Two approaches (slide 25)
Descriptive modelling: captures what the system looks like at one or more points in time. Examples: pictures, miniatures, biographies, statistics, regression, pattern recognition.
Rule-based modelling: captures how the system will behave, using dynamic rules that explain observations and predict future states. Examples: dynamical equations, theories, first principles, conceptual theories such as Darwin's evolution.
Rule-based modelling cycle (slide 26)
Observe the system.
Reflect on the possible rules behind what you observed.
Derive predictions and compare them with reality.
Repeat until you are satisfied (or run out of time or funding).
This avoids the "proving a hypothesis" problem, because the stopping point is the researcher's satisfaction. The slide asks which step is fundamentally difficult. Slide 31 points to step 2, coming up with the rules.
Observation exercises (slides 27–30)
Four time-series plots of "some quantity". The task is to imagine rules that could produce each one:
Constant: the system stays the same.
Exponential growth: slow at first, then rapidly faster, as in self-reinforcing growth.
Sawtooth: steady linear growth followed by sudden resets, repeating periodically.
Alternating pulses: periodic spikes upward and downward with flat stretches in between.
Why modelling is hard (slides 31–32)
Building a model is a personal process. It depends on your knowledge, your way of thinking and your experience.
Complex systems are especially hard to model because of networks, nonlinearity, emergence and self-organisation. The tools for them are computational modelling and simulation, and AI models (machine learning).
Five questions for modelling a complex system (slide 33)
What key questions do you want to answer?
At what scale do you describe the components (the "microscopic" level), and what rules govern their behaviour?
How is the system structured: what are the components and how do they interact?
What states can each component take?
How do states and interactions change over time?
Exercise 2.4 (slide 34)
Draw a schematic model of a real-world system you choose: its scale, components, states, connections and how those change over time. Then mentally predict what macroscopic behaviour a simulation of it would show.
How modelling methods developed (slide 35)
Descriptive methods: texts, pictures, diagrams, physical models, statistics.
These led into rule-based methods, in this order:
theories
dynamical equations
agent-based models
network models
cellular automata
The three model types used in this course:
Agent-based models: autonomous individuals (agents) follow rules and interact.
Network models: nodes connected by links; the structure of the connections shapes the dynamics.
Cellular automata: a grid of cells, each updating its state from its neighbours' states using a simple rule.

Part 5: Next lectures (slide 36)
interactive simulation of complex systems
cellular automata
network models
agent-based models
evolutionary systems
The Mind Viruses paper (arxiv.org/pdf/2608.10218) is recommended again as bonus reading.


Lecture 2 summary: Interactive Simulation of Complex Systems and Introduction to Cellular Automata
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (02.09.2026)

Part 1: Background and reading (slides 1–4)
Where to read more (slide 2)
Textbook: Sayama, Introduction to the Modeling and Analysis of Complex Systems (free PDF).
Ch. 1: introduction to complex systems
Ch. 2: complex systems modelling
Ch. 10: interactive simulation
Ch. 11: cellular automata
Code: the book's code examples, and the PyCX code examples (marked as useful for the project).
Recap: complex systems (slide 3)
small "simple" components
locally correlated, interacting parts
self-organisation over time
emergence over scale
"The whole is more than the sum of its parts" (Aristotle)
Interactive simulation (slide 4)
The core question of complex systems: what happens when there are very many dynamic components, and they interact in non-trivial ways?
Emergence and self-organisation both come from the fact that the system is made of a massive number of interacting components.
A simulation lets you watch that collective behaviour unfold.

Part 2: PyCX (slides 5–9)
What PyCX is (slide 5)
PyCX is a set of simple Python sample programs for simulating complex systems (github.com/hsayama/PyCX; old site: pycx.sourceforge.net).
It is designed to be easy: run a model, change its parameters, and run it again.
Every model is built from three functions: initialize, observe, update.
The template (slide 6)
Function
Role
initialize()
Sets the starting states of the system
observe()
Clears the canvas with cla() and draws the current state
update()
Advances the system by one discrete time step

global declares which variables these functions share. The last line, pycxsimulator.GUI().start(func=[initialize, observe, update]), launches the interactive window.
Exercise: run code 10.6 (slide 7)
A random-motion particle simulation:
Parameters: n = 1000 particles; sd = 0.1 (standard deviation of the Gaussian noise).
initialize: each particle gets x and y positions from normal(0, 1), a Gaussian (bell-curve) distribution with mean 0 and standard deviation 1. The particles start as a cloud around the origin.
observe: plots the particles as faint dots (alpha = 0.2) on a fixed area from −20 to 20 on both axes.
update: adds a small random step, normal(0, sd), to every coordinate.
What it shows: each particle performs a random walk, so the cloud slowly spreads out over time, like diffusion.
The slide includes a screenshot of the starting cloud.
Interactive parameter control (slide 8)
A parameter setter is a function like num_particles(val = n) that lets you change n from the GUI. It is registered with GUI(parameterSetters = [num_particles]).
Warning in the code: change the value only while the simulation is not running, then reset it before running again. Otherwise it causes an error.
Exercise 10.2: add a second parameter setter for sd, the noise level of the random motion.
Simulation without PyCX (slide 9)
The same model runs without the GUI. You call initialize() and observe() once, then loop update() and observe() (for t in range(1, 100)).
observe() saves each frame as an image file with savefig(str(t) + '.png'). The result is a numbered series of snapshots instead of a live window.

Part 3: Cellular automata, the basics (slides 10–17)
Definition (slide 10)
Automaton (plural: automata): a theoretical machine that changes its internal state based on its inputs and its previous state.
Cellular automata (CA): many automata on a regular spatial grid.
All cells update simultaneously.
Every cell uses the same state-transition function.
That function reads the states of the cell's neighbours.
The image shows shell pigment patterns of two gastropod (snail) species that look like CA patterns, modelled with CA (Chris King, University of Auckland).
Origin (slide 11)
What CA are: discrete dynamical systems that model complex behaviour from simple local rules, by updating cells on a lattice.
Inventor: John von Neumann. His aim was to study biological self-replication in machines, and a universal computer built from simple rules.
Key book: Theory of Self-Reproducing Automata, completed in 1966 by Arthur W. Burks from von Neumann's work in the 1940s. The diagram shows von Neumann's self-reproducing machine, with a constructing arm and an instruction tape.
Applications (slide 12)
Modelling:
molecular dynamics
hydrodynamics (fluid flow)
material properties
reaction-diffusion chemistry (chemicals that react and spread, forming patterns)
growth and morphogenesis (how organisms develop shape)
ecology and population evolution
traffic jams
social and economic dynamics
Computation: image processing, random number generation, cryptography.
The images show a 1D CA (a chain of cells) and a 2D CA (a grid).
CA as a "simplified universe" (slide 13)
A CA is the simplest possible universe that is capable of computation.
Space is a uniform D-dimensional grid of cells (D = 1, 2, …), and each cell holds some data.
Time advances in discrete steps.
The rules are the "physics" of this universe. They can be written as a finite state machine (FSM): a system with a limited set of states and rules for moving between them. At each step, every cell computes its new state from its old state and the states of its N closest neighbours.
Both time and space are discrete.
Cell as an automaton (slide 14)
This is a diagram with no text on the slide:
A biological cell combines extracellular information (signals from outside) and intracellular information (its internal state) through regulatory "decoding".
The decoding selects either no action or one of several cell actions (0 … n).
The outcome feeds back into the next decoding.
What it implies: a living cell behaves like an automaton. Its next state depends on its inputs and its current state.
Formal definition (slide 15)
A CA consists of identical automata (cells or sites) placed on lattice points, usually in 1, 2 or 3 dimensions.


Each cell's state over time follows:

 s_{t+1}(x) = F( s_t(x + x₀), s_t(x + x₁), …, s_t(x + x_{n−1}) )


s_t(x) is the state of the cell at position x at time t.
F is the state-transition function.
N = {x₀, …, x_{n−1}} is the neighbourhood.
Configuration: the function s_t, i.e. the spatial pattern the whole CA shows at time t.


Neighbourhood shape: usually centred on the cell itself (x₀ = 0) and local (|x_i − x₀| ≤ r). r is the radius, how far the neighbourhood reaches.


Why a regular grid: in von Neumann's time there was no empirical data on how real-world systems are connected. Assuming a regular, homogeneous space was a reasonable first step. Network models extend this later in the course.


How a CA works (slide 16, Figure 11.1)
Neighbourhood: centre (C) plus top (T), right (R), bottom (B) and left (L).
State set: {white, grey}, i.e. binary.
Process: for each cell, read its neighbourhood at time t, look up the matching entry in the state-transition table, and write the result into the configuration at time t+1.
Table size: 5 binary cells give 2⁵ = 32 possible combinations (CTRBL), each mapped to an output state.
Ways to express the transition function: a lookup table, a mathematical formula, a higher-level algorithm, or a neural network.
Common 2D neighbourhoods (slide 17, Figure 11.2)
Von Neumann neighbourhood: the cell plus its 4 orthogonal neighbours (up, down, left, right), 5 cells in total.
Moore neighbourhood: the cell plus all 8 surrounding cells, including diagonals, 9 cells in total.

Part 4: Examples and properties (slides 18–27)
1D CA and Rule 90 (slides 18–19)
In a 1D CA, each cell has at most two neighbours (left and right).
Elementary CA: binary states and radius 1, so each neighbourhood has 3 cells.
3 binary cells give 2³ = 8 possible neighbourhood patterns.
Each pattern can map to 0 or 1, giving 2⁸ = 256 possible rules.
Rule naming: write the 8 outputs (for neighbourhoods 111 → 000) as a binary number and convert it to decimal:
01011010 (base 2) = 0·2⁷ + 1·2⁶ + 0·2⁵ + 1·2⁴ + 1·2³ + 0·2² + 1·2¹ + 0·2⁰ = 90
Rule 90 output: starting from a single active cell, the pattern over time draws a self-similar triangle fractal (Wolfram, 1983). Time runs downward, one row per step.
2D CA (slide 20)
In a 2D CA, the whole 2D image is replaced at every time step. The slide shows a grid snapshot as an example.
Properties (slide 21)
Cell types:
Quiescent: a resting state. A quiescent cell stays the same if all its neighbours are quiescent too.
Active: any cell that is not quiescent.
Boundary conditions (how the edge of the grid is handled):
No boundaries: infinite space filled with quiescent cells.
Periodic: the edges wrap around, so the grid behaves like a ring (1D) or a torus (2D).
Cut-off: edge cells simply have fewer neighbours.
Fixed: edge cells are held at a fixed state.
Totalistic CA: the next state depends only on the sum of the states in the neighbourhood, not on which positions hold them.
Exercises 11.1 and 11.2 (slides 22–23)
Exercise 11.1: a 1D totalistic CA with radius 1 (3-cell neighbourhood) and periodic boundaries. Each cell becomes round(S/3), where S is the local sum. In practice the cell becomes 1 if at least 2 of the 3 cells are 1. The task is to fill in steps t = 1 to 4 from the given starting row.
Exercise 11.2: a 2D totalistic CA with a von Neumann neighbourhood (5 cells) and no boundary. Each cell becomes round(S/5), so it becomes 1 if at least 3 of the 5 cells are 1. The task is to fill in t = 1 to 3 from the given grey "H"-shaped start.
Majority rule (slide 24)
Both exercises are examples of the majority (voting) rule: a cell's next state is whatever the majority of its neighbourhood holds.
Figure 11.4 (Moore neighbourhood): random noise at time 0 gradually self-organises into geographically separated patches of each state (shown at times 1, 2, 3 and 50).
Parity rule (slide 25)
Rule: s_{t+1}(x) = Σ s_t(x + x_i) (mod k), i.e. the neighbourhood sum taken modulo k.
Binary case (k = 2): this equals XOR. A cell becomes 1 when an odd number of its neighbours are 1.
Figure 11.5 (von Neumann neighbourhood): any initial pattern replicates and propagates. Starting from a small dot pattern, or from the word "XOR", copies of the original reappear spread outward over time (for example 5 copies of "XOR" at times 16 and 32).
Game of Life (slides 26–27)
Created by John Conway. The slide shows a Wikipedia animation of patterns evolving on the grid.
The "Rules of Life" (binary states, Moore neighbourhood):
Situation
Result
Name
Alive cell, fewer than 2 live neighbours
Dies
Loneliness
Alive cell, more than 3 live neighbours
Dies
Overcrowding
Alive cell, 2 or 3 live neighbours
Survives
Happiness
Dead cell, exactly 3 live neighbours
Becomes alive
Reproduction
Any other dead cell
Stays dead
—


Part 5: Next lectures (slide 28)
more cellular automata
network theory and network models
agent-based models and evolutionary systems
the brain and biological neural network models
Bonus: an interactive Game of Life at oimo.io/works/life/


Lecture 3 summary: Cellular Automata Part 2 and Neural Cellular Automata
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (16.09.2026)

Part 1: Opening case, the Hugging Face incident (slide 2)
The slide gives two sources: an OpenAI post on the incident and a METR investigation (26.08.2026). It does not describe the incident itself.
The two concerns it raises:
A swarm of AI agents can grow more capable as it grows larger, even when each individual agent is limited.
A collective can become misaligned even when every member is perfectly aligned.
Source: a LessWrong post on the origins of altruistic behaviour in the incident.
Link to the course: both concerns are emerging. The collective has properties its individual parts do not have.

Part 2: CA simulation in Python (slides 3–7)
The droplet rule (slide 3)
The model represents panic spreading among people in a gym after a fire alarm.
Rules (Moore neighbourhood):
A normal person becomes panicky if surrounded by 4 or more panicky people.
A panicky person stays panicky only with 3 or more panicky neighbours. Otherwise they return to normal.
Setup:
space: 2D, n × n with n = 100
boundaries: periodic (edges wrap around)
start: random, each person panicky with probability p and normal with probability 1 − p
Code 11.5 (slide 4)
Neighbourhood: the Moore neighbourhood is written as {(x′, y′) | x−1 ≤ x′ ≤ x+1, y−1 ≤ y′ ≤ y+1}, the cell plus its 8 surrounding cells.
initialize: sets each cell to 1 if random() < p, otherwise 0 (n = 100, p = 0.3).
observe: draws the grid in black and white with imshow.
update:
counts the active cells in the 3×3 block, including the cell itself;
the next state is 1 if count >= 4, otherwise 0.
Because the cell counts itself, a panicky cell with 3 panicky neighbours reaches 4 and stays panicky. This one condition therefore implements both rules.
Implementation details:
% n makes the grid wrap around, which is the periodic boundary.
Results are written to nextconfig, and then config and nextconfig are swapped. All cells therefore update at the same time (synchronous updating).
Outputs and exercises (slides 5–7)
Figure 11.7 (p = 0.1): after 20 steps almost all panic has died out.
Exercise 11.3: change the code to simulate the Game of Life from a random start.
Exercise 11.4: change the code to the majority rule. Test what happens when you change the initial ratio of states, increase the neighbourhood radius, or increase the number of states.
Figure 11.8: the majority rule with radius 5 shows coarsening: small patches merge into ever larger regions over time.
Figure 11.9 (p = 0.3): the result changes dramatically compared with p = 0.1.
The initial clusters join together and grow without stopping, until the whole space is panicky after about 40 steps.
The switch between "dies out" and "takes over" happens within a narrow range of p.
Phase transition: a change in the macroscopic properties of a collective system that occurs as its environmental or internal conditions are varied. Water freezing is the everyday example: a small change in temperature produces a qualitatively different state.

Part 3: Other CA types (slide 8)
Stochastic CA: the transition rules are probabilistic, so the same neighbourhood can lead to different outcomes.
Asynchronous CA: cells do not all update at once. Methods:
random: cells are picked to update in random order;
sequential: cells update one after another in a fixed order;
state-triggered: a cell updates when triggered by its own or its neighbours' state.
Asynchronous models are considered more robust and better suited to real-world problems, since nature has no global clock.
Neural cellular automata: CA whose rule is a neural network. They are covered in Part 5.

Part 4: Classic CA models (slides 9–16)
Each model has a matching exercise: implement it in Python and vary its parameters.
Turing patterns (slides 9–10)
Setup: a 2D grid of cells that are either passive (0) or active (1).
Mechanism:
A cell is activated by active cells nearby (within radius Rₐ).
Active cells farther away (within the larger radius Rᵢ) suppress it, but more weakly.
This is called short-range activation, long-range inhibition.
Rule:
aₜ(x) = wₐ·(active cells in Nₐ) − wᵢ·(active cells in Nᵢ)
The cell becomes 1 if aₜ(x) > 0, otherwise 0.
Result: spots and stripes, like animal skin patterns (Figure 11.10, t = 20).
Exercise 11.6: vary Rₐ and Rᵢ, then the weights wₐ and wᵢ.
Waves in excitable media (slides 11–12)
Biological basis: neural and muscle cells become excited by stimuli from nearby cells and fire an action potential (an electrical signal) that excites their neighbours. Afterwards each cell goes through a refractory period, during which it ignores further stimuli.
CA states: 0 = normal → 1 = excited (triggered by excited neighbours) → 2 … k = refractory → back to 0.
Effect: the refractory period makes signals travel in one direction, producing travelling waves across the tissue (Figure 11.11).
Exercise 11.7: change the excitation probability and the length of the refractory period.
Host–pathogen (slides 13–14)
States: 0 = empty, 1 = healthy host, 2 = infected host. Both 0 and 1 are quiescent.
Rules:
Healthy hosts grow stochastically (randomly, with some probability) into nearby empty sites.
A healthy host gets infected with a probability that depends on the number of infected neighbours.
Infected hosts die immediately or after some time, leaving empty space.
Exercise 11.8:
Change the infection probability.
Find when hosts and pathogens co-exist, when hosts are exterminated, and when both go extinct.
Plot the healthy and infected populations over time and look for patterns.
Epidemic / forest fire (slides 15–16)
States: 0 = empty, 1 = tree (placed with density p), 2 = burning, 3 = charred.
Rules: a tree catches fire if at least one neighbour is burning. A burning tree is charred after one step.
Question: does a single fire destroy the whole forest? The answer depends on p. The same model also describes how an epidemic spreads.
Exercise 11.9: compare the final results for different p, and plot the total burned area and the time until the fire stops, both as functions of p.
Monte Carlo simulation: run many independent simulations for each parameter value and average the results, because one random run is unreliable. The resulting statistical distribution gives more accurate and reliable conclusions.

Part 5: Neural cellular automata (slides 17–26)
Motivation (slide 17)
Monolithic neural networks (deep learning): single large networks, illustrated by the Transformer architecture and a fully connected network.
The neocortex: built from repeated local units.
It is organised into macrocolumns made of minicolumns, about 2×10⁸ of them.
Each minicolumn spans layers L1–L6, with specific neuron types (pyramidal, stellate, regular-spiking, bursting, corticothalamic, corticocortical).
Implication: the brain is modular and local rather than monolithic. This motivates NCA, many small identical units interacting locally.
Evolved neural CA: CA-NEAT (slide 18)
Nichele, Ose, Risi & Tufte, IEEE Transactions on Cognitive and Developmental Systems, 2018.
Rule network:
The cell's von Neumann neighbourhood (5 cells) is converted from discrete to continuous values.
These values go into an evolved CPPN (Compositional Pattern Producing Network, a neural network built from varied functions that is good at generating patterns).
The network has two outputs, and the larger one ("select max") becomes the next state.
NEAT (NeuroEvolution of Augmenting Topologies) evolves both the network's weights and its structure.
Results:
Figure 4.6 ("Tricolor" morphogenesis): one solution reaches a point attractor (a state that no longer changes) equal to the target pattern. Most solutions instead ended in cycles.
Figure 4.13: one CA reaches the target pattern at step 7, then settles into a different point attractor.
Google's Growing Neural CA (slides 19–23)
A 2D, multichannel, continuous CA (distill.pub/2020/growing-ca; also a self-organising MNIST version), shown growing a lizard image.
Cell state:
16 channels per cell, each with values from 0.0 to 1.0;
the first 4 channels are R, G, B, A (colour plus alpha, i.e. opacity / "aliveness");
Moore neighbourhood (9 cells).
Perception:
Each channel is filtered with Sobel x, Sobel y and the cell's own value. Sobel filters estimate how values change horizontally and vertically, so a cell can sense the gradients around it.
The combined result (the slide says "summed") forms a perception vector that is fed into a neural network, which outputs an update for each channel.
Stochastic update: cells update at "random" intervals, so there is no global synchronised clock, as in real biology.
Alive masking: a cell is zeroed (empty) if no cell in its neighbourhood has alpha > 0.1. This stops empty cells from contributing to the computation.
The three experiments (slides 24–26)
Experiment
Goal
Method
1. Growing
Grow the target image from a seed
Loss is the pixel-wise RGBA difference from the target. The target must be reached after a random number of updates, sampled between steps 64 and 96.
2. Persistent
Keep the pattern stable over a long time
Long runs are too costly to train directly. A sample pool strategy instead seeds training from states of earlier iterations, always including the zygote (single starting cell). The aim is an attractor state, a pattern the system returns to and stays in.
3. Regenerate
Repair damage
The grown structure is damaged during training, so the NCA learns to regrow missing parts.


Part 6: Bonus slides, not part of the syllabus (slides 27–41)
NCA for a control task (slides 28–36)
Variengien, Pontes-Filho, Glover & Nichele, Innovations in Machine Intelligence, 2021.
Question: can a self-organising "brain" also be a functional machine?
Task: cart-pole balancing, a standard toy problem: keep a pole upright on a moving cart.
Observation: 4 values: cart position, linear velocity, pole angle, angular velocity.
Action: push the cart left or right.
Reward: rₜ = cos(xπ/2L)² on normal steps and −100 on the final (failed) step. The reward is highest with the cart near the centre (x = 0).
Learning objective: estimate the reward expected after each action.
Transition: (sₜ, aₜ, rₜ, sₜ₊₁), i.e. state, action, reward, next state.
Q-value: Q(sₜ, aₜ) = E[rₜ₊₁ + γrₜ₊₂ + γ²rₜ₊₃ + …], the expected future reward, where γ (the discount factor) makes later rewards count less.
Grid:
input cells (red) hold the 4 observations, each placed twice;
output cells (yellow) give "Left" and "Right";
intermediate cells (purple) do the computing.
Cell channels:
information, hidden, input-identifier and output-identifier channels;
some channels are fixed (e.g. observations written into input cells, identifiers marking cell type) and the rest are updated;
the output value is read from the output cells' information channel.
Update rule: perception (20 learnable 3×3×6 filters) → ReLU → dense layer (30) → ReLU → dense layer (6, one per channel) → stochastic update, added to the current state.
Results:
balances the pole in 9 independent runs over 1000 steps;
runs in two phases: a growing phase (first 50 steps), then a long-term stable control/computing phase;
recovers after damage (avariengien.github.io/self-organized-control).
Neural Cellular Robot Substrate (slides 37–38)
GECCO 2022, Pontes-Filho et al.
A single NCA both grows a modular robot's body and controls it: body–brain co-evolution.
Phases: a developmental growth phase (body with light sensor, wheels and tissue), then a control phase.
Architecture: convolution + ReLU (30 filters of 3×3×n), dense + ReLU (30), dense (n), with alive masking.
Task: light chasing, i.e. the robot moves toward a light source.
Spiking NCA for soft robots (slide 39)
Best paper award at the ICLR 2022 workshop "From cells to societies".
Setup: each module of a soft robot is controlled by a small network that exchanges signals with its neighbours (north, east, south and west inputs/outputs), using sensors (S₁, S₂) and an actuator (A).
Spiking neuron: it adds up incoming spikes, and when its internal state crosses a threshold (Th) it fires an output spike and resets. This works more like a biological neuron.
EngramNCA and ARC-NCA (slide 40)
EngramNCA: an NCA model of memory transfer.
ARC-NCA: developmental solutions to the ARC benchmark (Abstraction and Reasoning Corpus), a set of grid puzzles that test abstract reasoning.
It won a runner-up paper award ($2.5k) in ARC Prize 2025 (Guichard, Reimers, Kvalsund, Lepperød, Nichele).
Model
Mean log(loss)
Solve rate
Cost ($/task)
NCA
−4.31
10.7%
≈ 3e-4
EngramNCA v1
−3.63
6.5%
≈ 3e-4
EngramNCA v2
−4.03
9.2%
≈ 4e-4
EngramNCA v3
−4.35
12.9%
≈ 4e-4
EngramNCA v4
−4.20
10.3%
≈ 5e-4
ChatGPT 4.5
N/A
10.3%
0.29

What the table implies: EngramNCA v3 has the best solve rate, and the NCA models match or beat ChatGPT 4.5 at roughly 1/1000 of the cost per task.
Reverse Game of Life (slide 41)
A Quanta Magazine article. CA normally go from simple rules to elaborate structures. Researchers can now start from a desired structure and reverse-engineer the rules that build it.

Part 7: Next weeks (slide 42)
network theory and network models
presentation of group projects
agent-based models and evolutionary systems
the brain and biological neural network models


Lecture 5 summary: Network Models Part 2
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (14.10.2026)

Part 1: Reading and recap (slides 1–6)
Where to read more (slide 2)
Textbook: Sayama, Introduction to the Modeling and Analysis of Complex Systems (free PDF).
Ch. 1: introduction to complex systems
Ch. 2: complex systems modelling
Ch. 10: interactive simulation
Ch. 11: cellular automata
Chs. 15–17: networks
Code: the book's code examples, and the PyCX code examples (useful for the project).
Recap from Lecture 4 (slides 3–6)
Three model categories:
Dynamics on networks: node states change while the topology stays fixed.
Dynamics of networks: the topology itself changes, used to study how structures arise, how robust or vulnerable networks are, and how to improve them.
Adaptive networks: node states and topology change together (co-evolution).
Local majority rule on a social network:
states are 0/1; each person adopts the majority of themselves plus their neighbours;
all update simultaneously, starting from random states.
SIS epidemic model:
Susceptible → Infected with probability pᵢ per infected neighbour;
Infected → Susceptible with recovery probability pᵣ;
both are 0.5 in Code 16.6; the alternative is the SIR model.
Exercises 16.4 and 16.5:
vary pᵢ or pᵣ to find when a pandemic occurs, and whether the transition is gradual or sharp;
repeat on a much larger random network.

Part 2: Continuous model and dynamics of networks (slides 7–8)
Diffusion model, continuous state and time (slide 7, Code 16.7)
Continuous: unlike the 0/1 models so far, each node holds a real-valued state (such as an amount of a substance or an opinion strength), and time advances in small steps Δt.


Update rule:

 cᵢ ← cᵢ + α·(Σⱼ cⱼ − cᵢ·deg(i))·Δt


The sum runs over node i's neighbours.
This equals adding α·Σ(cⱼ − cᵢ)·Δt, so each node moves toward its neighbours' values: high values flow to low ones.
Parameters: α = 1 (the diffusion constant, i.e. how fast values spread) and Δt = 0.01.


Result (Figure 16.5): a black-and-white starting pattern blends over time into similar grey values across the network.


Simulating dynamics of networks (slide 8)
Small-world networks by random edge rewiring (small-world.py, Figure 16.9):
The network starts as a regular ring, with each node linked to its nearby neighbours.
Edges are rewired at random over time, adding shortcuts across the ring.
Small-world means most nodes can reach each other in only a few steps, even in a large network.
Scale-free networks by preferential attachment (barabasi-albert.py, the Barabási–Albert model):
Preferential attachment: new nodes connect more often to nodes that already have many links ("the rich get richer").
This produces a power-law degree distribution, P(k) ~ k^(−γ), with γ = 3 in Figure 16.10.
Linear plot: a sharp drop. Most nodes have few links, while a few hubs have very many.
Log-log plot: a straight line, the signature of a power law.
Scale-free means the distribution has no "typical" node degree.

Part 3: Adaptive networks (slides 9–11)
Adaptive epidemic model (slides 9–10, SIS-model-adaptive.py)
Idea: if a friend has the flu, you avoid visiting them until they recover. Behaviour responding to the disease changes the social ties, which in turn changes how the disease spreads.
Implementation: this is added to the SIS model with a third parameter, pₛ: the probability that a susceptible node cuts its link to an infected neighbour.
Figure 16.13 (pᵢ = 0.5, pᵣ = 0.2, pₛ = 0.5): infected nodes (black) become cut off as links are removed. The network fragments and the infection dies out.
Exercise 16.19:
On a larger random network, with pᵢ = 0.5 and pᵣ = 0.2, vary pₛ systematically.
Find the condition under which the pandemic is eventually eradicated.
Repeat on other topologies (small-world, scale-free) and compare.
Adaptive diffusion model (slide 11, net-diffusion-adaptive.py)
Idea: this is the adaptive version of the diffusion model. The weight (strength) of each social tie grows or weakens depending on how different the two connected nodes' states are.
Homophily: the observed sociological fact that people tend to connect with others similar to themselves. This model is a simplified form of it.
Figure 16.14: links between dissimilar nodes fade, and the network splits into two separate groups (white and black).

Part 4: Network analysis, size, density and percolation (slides 12–17)
Size (slide 12, Code 17.1)
A network's size is its number of nodes and edges. For the karate club: g.number_of_nodes() → 34 and g.number_of_edges() → 78.
Density (slide 13)
Density is the fraction of all possible edges that actually exist, a value between 0 and 1.
For n nodes and m edges:
Network type
Formula
Undirected
ρ(G) = m / [n(n−1)/2] = 2m / [n(n−1)]
Directed
ρ(G) = m / [n(n−1)]

Code 17.2: nx.density(g) gives 0.139 for the karate club, i.e. about 14% of possible friendships exist.
Percolation (slides 14–17)
Size and density say little about a network's actual topology (shape): many differently shaped networks share the same size and density.
They can, however, predict network percolation: whether the nodes are connected enough to form a giant component visible at the macroscopic scale.
Erdős–Rényi random graph (erdos_renyi_graph): n nodes, with each pair connected with probability p. It is named after two Hungarian mathematicians who studied random graphs in the 1950s.
Code 17.3 / Figure 17.1: 100 nodes at p = 0.0001, 0.001, 0.01 and 0.1. The network goes from completely disconnected to one giant network containing all nodes.
Code 17.4 / Figure 17.2:
p starts at 0.0001 and is multiplied by 1.1 each step up to 0.1;
each step records the size of the largest connected component, plotted on log-log axes;
a percolation transition occurs around p = 10⁻².
Definitions:
Giant component: a connected component whose size is on the same order of magnitude as the whole network.
Network percolation: the appearance of a giant component in a random graph. It occurs when the average node degree is above 1. With 100 nodes, p = 0.01 gives an average degree of about 1, which matches the transition point.

Part 5: Network analysis, distances (slides 18–20)
Shortest path length (slide 18)
Network analysis measures topology beyond size and density. Many of its tools come from social network analysis in sociology.
Shortest path length: the minimum number of steps from one node to another.
In undirected networks it is the same in both directions.
In directed networks it generally is not.
Example (karate club):
nx.shortest_path_length(g, 16, 25) → 4 (Code 17.5);
nx.shortest_path(g, 16, 25) → [16, 5, 0, 31, 25] (Code 17.6), i.e. 4 steps through 3 intermediate nodes. The path is highlighted in the figure.
Metrics based on shortest paths (slides 19–20)
d(i→j) is the shortest path length from i to j, and d(i→i) = 0.
Metric
Formula
Meaning
Characteristic path length
L = Σ d(i→j) / [n(n−1)]
Average shortest path over all node pairs, i.e. the expected distance between two random nodes. It shows how "big" or "small" the network's world is, and works for both directed and undirected networks.
Eccentricity
ε(i) = maxⱼ d(i→j)
How far node i is from the farthest node
Diameter
D = maxᵢ ε(i)
The largest eccentricity: how far apart two nodes can be. Nodes with ε = D are peripheries.
Radius
R = minᵢ ε(i)
The smallest eccentricity: the fewest steps needed to reach every node from the best starting point. Nodes with ε = R are centers.


Part 6: Network analysis, node and structure measures (slides 21–24)
Centrality (slide 21)
Using eccentricity: a message sent from a center node (minimal eccentricity) reaches every node in the shortest time.
Degree centrality: c_D(i) = deg(i) / (n − 1), the fraction of all other nodes that a node is directly connected to.
Other measures:
Betweenness centrality: the probability that the shortest path between two random nodes passes through this node. It identifies "bridges" or bottlenecks.
Closeness centrality: how close a node is, on average, to all others. Nodes with short average distances score high.
Eigenvector centrality: a node is important if it is connected to other important nodes.
PageRank: a variation of eigenvector centrality developed by Larry Page and Sergey Brin (Google's founders) in the late 1990s to rank web pages. It measures the long-run probability that a random walker moving through the network is standing on node i (with some extra assumptions).
Clustering (slide 22)
What it measures: how densely nodes are connected within a local area of the network.


Clustering coefficient:

 C(i) = (number of connected pairs among i's neighbours) / [deg(i)(deg(i) − 1)/2]


The denominator is the number of possible neighbour pairs; the numerator is the number actually connected.
The result is the probability that two of i's neighbours are also neighbours of each other ("are my friends also friends with each other?").
It assumes an undirected network.
Average clustering coefficient: C = Σ C(i) / n, the clustering level of the whole network.


Degree distribution (slide 23)
Definition: P(k) = |{i | deg(i) = k}| / n, the probability that a node has degree k.
Karate club (Code 17.13), a histogram of degrees: most members have 2–4 friends, and a few hubs have 10–17.
Scale-free network: a power law, which falls steeply on a linear scale and forms a straight line on log-log axes.
Communities (slide 24)
Community: a set of nodes connected more densely to each other than to the rest of the network. Depending on the definition, communities may or may not overlap.
Modularity: the extent to which a network is organised into multiple communities.
Figure 17.13: three dense clusters (red, blue, yellow) joined by only a few links.
There are dozens of different ways to define and detect communities.

Part 7: Extra material, not part of the syllabus (slide 25)
M. Newman, The structure and function of complex networks (JSTOR)
M. Newman, Community structure in social and biological networks (PNAS)
A. Barabási, Linked: The New Science of Networks

As in Lecture 4, the code uses NetworkX 1.x syntax. On current versions, g.node[i] becomes g.nodes[i], nodes_iter() becomes nodes(), and hist(g.degree().values()) becomes hist(dict(g.degree()).values()).


 Lecture 6 summary: Agent-Based Models
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (21.10.2026)

Part 1: Reading and introduction (slides 1–6)
Where to read more (slide 2)
Textbook: Sayama, Introduction to the Modeling and Analysis of Complex Systems.
Ch. 1: introduction to complex systems
Ch. 2: complex systems modelling
Ch. 10: interactive simulation
Ch. 11: cellular automata
Chs. 15–17: networks
Ch. 19: agent-based models (highlighted as new for this lecture)
Recent papers: abmhub.cs.ucl.ac.uk/2025/
What ABMs are (slides 3–4)
One of the most general frameworks for modelling and simulating complex systems.
You build many virtual individuals (agents) and simulate their behaviour explicitly on a computer.
ABMs include cellular automata and dynamical networks as special cases. A CA is like agents fixed to grid positions; a network is like agents linked by fixed connections.
Definition: agent-based models are computational simulation models that involve many discrete agents.
Figure 19.1: agents in a shared environment, interacting with each other. Each agent carries attributes such as position, age, gender, knowledge, memory, experience and emotion.
Properties of agents (slide 5)
Agents:
have internal properties (their own state);
are spatially localised (they have a position);
perceive the environment;
interact locally with other agents, following predefined rules;
operate with no central supervisor;
may learn autonomously;
may produce non-trivial collective behaviour as a whole, i.e. emergence.
Developing an ABM (slide 6, from Macal & North 2006)
Identify the agents and get a theory of how they behave.
Identify the agents' relationships and get a theory of how they interact.
Get the data you need about the agents.
Validate the agent behaviour models, as well as the model as a whole.
Run the model and analyse the output.

Part 2: Two ways to use ABMs (slide 7)
Approach
Starting point
Goal
Scale logic
A
Assumptions derived from empirically observed phenomena
Make predictions: produce previously unknown collective behaviour
Micro-known → macro-unknown
B
Hypothetical assumptions
Explore and develop new explanations for observed collective phenomena
Micro-unknown → macro-known

Approach A uses validated theories of individual behaviour to predict what the group will do.
Approach B tests whether guessed individual rules can reproduce something already observed at the group level.

Part 3: Implementing ABMs (slides 8–10)
Implementation steps (slide 8)
Decide which data format will represent each agent's properties.
Create a population of agents in that format.
Write code to visualise the agents' current states, plus any other observation or analysis tools you need.
Write code to update each agent's state based on the model's assumptions.
Design tasks (slide 9)
Design the data structure for the agents' attributes.
Design the data structure for the environment's states.
Describe how the environment behaves on its own.
Describe how agents interact with the environment.
Describe how agents behave on their own.
Describe how agents interact with each other.
Agents in Python (slide 10)
Python's dynamic classes work as a simple data structure for agents:
class agent: pass defines an empty class (Code 19.1);
a = agent() creates an agent (Code 19.2).
Attributes are added freely (Code 19.3): a.x = 2, a.y = 8, a.name = 'John', a.age = 21. Reading a.x returns 2 and a.name returns 'John'.

Part 4: Schelling's segregation model (slides 11–16)
The model (slide 11)
History: the very first ABM, proposed in the early 1970s by Thomas Schelling, who later won the 2005 Nobel Prize in Economics.
Purpose: to explain why people of different ethnic backgrounds tend to segregate geographically.
Approach: it uses approach B, reproducing a macro-known pattern from hypothetical micro-level rules.
Assumptions:
Two types of agents are spread over a finite 2D space.
In each iteration, one randomly chosen agent looks at its neighbourhood. If the fraction of same-type neighbours is below a threshold, it jumps to a random new location.
The slide stresses that the rule is extremely simple.
The finding (slide 12)
Main question: how high must the threshold be for segregation to occur?
Intuition: segregation should need strongly homophilic agents (agents who strongly prefer their own type), with a threshold around 80%.
Result:
Schelling showed that the critical threshold can be much lower than expected, so segregation can happen even when people are not very homophilic.
Counter-intuitively, very high homophily can produce a mixed society: agents keep moving and never settle into a stationary state.
Both are emergent behaviours that can be observed in simulation.
Code 19.8: segregation.py (slides 13–14)
Parameters:
n = 1000 agents;
r = 0.1 (neighbourhood radius);
th = 0.5 (moving threshold).
initialize: each agent gets a random type (randint(2), so 0 or 1) and a random position (x, y) in the unit square.
observe: plots type 0 as white circles ('wo') and type 1 as black circles ('ko') on the area [0,1] × [0,1].
update:
Pick one random agent.
Its neighbours are all other agents within distance r: (Δx)² + (Δy)² < r².
If it has neighbours, compute q, the fraction of neighbours of the same type.
If q < th, the agent moves to a random new position.
One agent updates at a time, so the model is asynchronous.
Output and exercise (slides 15–16)
Figure 19.2: a random mix at the start gradually forms clusters of same-type agents.
Exercise 19.2:
Vary th, r and/or n (population size, i.e. density) systematically.
Find the conditions under which segregation occurs.
Check whether the transition is gradual or sharp.

Part 5: Agent–environment interaction (slides 17–20)
Exercise 19.4: diffusion-limited aggregation, DLA (slide 17)
DLA is a growth process: clusters of particles grow from random diffusion.
Particles: there are two types, as in Schelling's model.
Movable particles diffuse in 2D space by random walk.
Immovable particles do nothing.
Rule: when a movable particle "collides" with an immovable one (comes close enough), it becomes immovable forever. This is the only interaction.
Task:
Start with all particles movable except one immovable "seed" at the centre, and observe the spatial pattern that emerges.
Then try multiple seeds placed randomly, and watch how the clusters interact at macroscopic scales.
A finished simulator exists on the PyCX site, but students should try writing their own first.
Design checklist (slide 18)
The same six design tasks as slide 9 are repeated here, framed for agent–environment models. Tasks 2–4 (environment states, environment behaviour, agent–environment interaction) now matter.
Garbage collection by ants (slides 19–20, Exercise 19.8)
Origin: first presented by Mitchel Resnick in Turtles, Termites and Traffic Jams.
Setup: many small pieces of garbage are scattered in 2D space, and ants wander randomly.
Rules, applied when an ant reaches a spot with garbage:
If the ant is holding garbage, it drops it there.
If it holds nothing, it picks up a piece.
Question: will these "brainless" insects scatter the garbage even more?
Answer (if implemented correctly): the ants spontaneously collect garbage into piles and clear the space over the long run.
Lesson: emergent collective behaviour can be counter-intuitive.

Part 6: Ecological and evolutionary models (slides 21–26)
Birth and death of agents (slide 21)
Each update must:
check whether each agent survives to the next step:
if yes, its state is updated as needed;
if no, it is removed from the list of current agents;
simulate the birth of new agents, which are added to the end of the list.
Predator–prey model (slides 22–23)
Setup: rabbits and foxes wander and reproduce in space.
Rules:
Foxes move faster than rabbits.
A rabbit survives if it is not caught by a fox.
A fox survives if it has eaten a rabbit recently.
A fox's reproduction depends on whether it successfully eats rabbits.
Figure 19.6 (Code 19.18): a spatial snapshot plus population curves. The prey and predator populations oscillate, and predator peaks follow prey peaks.
Exercises 19.9 and 19.10 (slide 24)
19.9: the model sometimes leads to extinction of the predators, or of both species. Design a strategy to make coexistence more robust and sustainable, implement it and test it. Options include:
adjusting parameters;
changing behavioural rules;
adding structures to the space.
19.10: add a spatially distributed food resource (e.g. grass) that prey need to survive and reproduce.
It grows and diffuses on its own, and decreases when eaten.
Study how this third species changes the ecosystem's dynamics.
Evolution of agents (slide 25, Code 19.24: predator-prey-abm-evolvable.py)
Evolution is a simple but powerful process by which a population can spontaneously optimise its attributes for survival.
Three components of evolution:
Component
Meaning
Inheritance
Offspring have attributes similar to their parents
Variation
Attributes differ within the population, mainly from imperfect inheritance (e.g. mutation)
Selection
Different attributes give different chances of survival (fitness)

When all three are present, evolution can occur in any kind of system: biological, social, cultural or informational.
Exercises 19.11–19.13 (slide 26)
19.11: change observe to show the distribution of m (movement magnitude, i.e. mobility) among prey and predators. Do the values converge or keep changing?
19.12: compare the original and evolutionary models systematically. Does evolution make coexistence more robust and sustainable?
19.13: make the prey's and predators' reproduction rates evolvable too, in addition to movement, and watch how they evolve over time.

Part 7: Bonus material (slide 27)
Two links, given without description on the slide:
arxiv.org/pdf/2304.03442.pdf
openai.com/index/neural-mmo/

The code here also needs updating for current Python: xrange is Python 2 only and should be replaced with range.


Lecture 7 summary: Artificial Evolution
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (28.10.2026)

Part 1: Evolutionary computation, the idea (slides 1–6)
Goal: optimisation (slide 2)
The setup:
the user has a broad idea of the universe of possible solutions;
the user has a way to measure quality;
the computer's job is to search the possible space for good solutions.
Nature as the example:
Element
In nature
Universe of possible
"Physics"
Quality
Ability to be alive
Computer
Nature itself
How
Natural evolution

The slide shows the title page of Darwin's On the Origin of Species.
Evolution, a basic scheme (slide 3)
The scheme:
a population of individuals competes for limited resources;
the population is dynamic: individuals die and are born;
the fittest individuals survive and reproduce more than the others;
offspring inherit traits from their parents, so they are similar but not identical.
When this is done on or by a computer, it is called evolutionary computation.
Design questions to answer:
What is an individual?
What is a population?
What are the resources?
How do individuals compete?
How is fitness measured?
How do individuals reproduce?
Evolutionary search loop (slide 4)
The cycle:
Start from an initial (diverse) population.
Fitness calculation ranks the individuals, shown as a podium with places 1, 2 and 3.
The best individuals reproduce.
Their offspring are mutated.
The new population returns to fitness calculation.
Worked example:
Crossover: parent A = [7 | 11 | 3] and parent B = [11 | 2 | 8]. The child takes the first part from A and the rest from B: [7 | 2 | 8].
Mutation: one value in the child changes, giving [7 | 3 | 8].
Three components of evolution (slide 5)
This is the same box as in Lecture 6.
Component
Meaning
Inheritance
Offspring have attributes similar to their parents
Variation
Attributes differ within the population, mainly from imperfect inheritance (e.g. mutation)
Selection
Different attributes give different chances of survival (fitness)

When all three are present, evolution can occur in any kind of system, not only biological ones.
Example: evolved antenna (slide 6)
What it is: the antenna of NASA's 2006 ST5 spacecraft. Its complicated, irregular shape was found by an evolutionary design program, which searched for the best radiation pattern.
The photos:
(a) the best evolved antenna for the initial gain-pattern requirement (ST5-3-10);
(b) the best evolved antenna for the revised specifications (ST5-33-142-7).
Source: Hornby et al., Automated antenna design with evolutionary algorithms, Space 2006.
What it implies: evolution can find good designs that a human engineer would be unlikely to come up with.

Part 2: Individuals and populations (slides 7–10)
Individual: phenotype and genotype (slide 7)
Phenotype: the candidate solution itself. Examples:
a program in a given programming language;
a set of numerical parameters;
a picture.
Genotype: how that solution is stored internally. Options:
the solution itself (program, parameter set, picture, …);
a well-defined data structure, such as a fixed- or variable-length bit string, or an abstract syntax tree (a tree representation of a program's structure).
Why separate genotype and phenotype (slide 8)
To resemble nature, where DNA (genotype) differs from the organism (phenotype).
To ease manipulation:
reproduction: crossover and mutation are simple operations on a genotype;
reuse: the genotype-to-phenotype mapping defines how bit strings or numbers are turned into actual solutions that can be evaluated.
Population and competition (slide 9)
A population is a set of individuals with a fixed (maximum) size.
"Limited resources" means a place in the population.
Population dynamics: when a new individual is born, another must leave (die). The key question is which one.
Population dynamics, one generation (slide 10)
(Optional) Keep the best n individuals unchanged for survival. This is called the elite (elitism).
Select parents for reproduction, e.g. with fitness-proportional selection.
Generate offspring, either:
from one parent with mutation, or
from two parents with crossover plus mutation.
Repeat until the new population is full. One full cycle is a generation.

Part 3: Genetic operators (slides 11–14)
Selection (slide 11)
Fitness-proportional selection:
Take each individual's numerical fitness.
Pick an individual at random, with probability proportional to its fitness. The better it is, the more likely it is chosen.
Rank-proportional selection:
Rank the individuals by fitness.
Pick an individual at random, with probability proportional to its rank. The better it is, the more likely it is chosen.
Key point: less fit individuals still have a small chance of being selected.
Mutation for bit-string genotypes (slide 12)
Method: the classic option is probabilistic bit-flip mutation.
Copy the parent genotype gp as the child genotype gc.
Flip each bit of gc (0→1 or 1→0) with probability p.
Typical value: p = 0.01.
Example: two bits differ between gp and gc.
gp = 001010011101010101000100101 … (bits before mutation)
gc = 001010111101010101100100101 … (two flipped bits, shown in red on the slide)
Crossover (slide 13)
One-point crossover: cut both parents at one point. The child takes the first part from parent 1 and the rest from parent 2.
gp1 = 00101001110101010 | 1100100101
gp2 = 11101010101001010 | 0101110111
gc = 00101001110101010 | 0101110111
Two-point crossover: cut at two points. The child takes the middle segment from parent 2 and the outer parts from parent 1.
gp1 = 0010100 | 1110101010 | 1100100101
gp2 = 1110101 | 0101001010 | 0101110111
gc = 0010100 | 0101001010 | 1100100101
Population initialisation (slide 14)
totally random, or
more specific approaches that depend on the genotype type.

Part 4: Running and assessing an evolutionary algorithm (slides 15–18)
Fitness (slide 15)
Definition: an individual's ability to solve the problem at hand. It can be a countable quality to increase, or an error to decrease when the solution is executed.
Practical questions:
Is my EA (evolutionary algorithm) working?
When should I stop it?
Typically at least 30 runs are needed, because evolution is random and one run is not reliable.
Plot: fitness f(i) over 100 generations, falling from about 1.02 to about 0.94. This corresponds to an error being minimised. The drop is fast early on and then levels off.
Diversity and variational inheritance (slide 16)
Exploitation means refining solutions close to the current good ones. Exploration means searching new, distant areas.
Population diversity:
not diverse enough → too much exploitation → the search gets stuck in a local minimum (a solution that looks best nearby but is not the best overall);
diverse enough → good.
Variational inheritance: how much should children differ from their parents?
Too similar: too much exploitation, leading to a local minimum and no or slow evolution.
Too different: no exploitation, only coarse exploration, which amounts to random search.
Fitness landscape (slide 17)
Concept: a fitness landscape maps every genotype to its fitness, like a terrain whose height is fitness.
Key questions:
How are genotype and fitness related?
What does a small step in the genotype correspond to in fitness?
The figure (Nature Reviews Molecular Cell Biology) shows different landscape shapes:
flat regions with isolated peaks;
rugged landscapes with many peaks;
a single smooth peak;
several peaks.
What it implies: a smooth landscape is easy to climb step by step. A rugged one traps the search on local peaks.
Evolution in action (slide 18)
Video: youtube.com/watch?v=4pdiAneMMhU

Part 5: Types of evolutionary algorithms (slides 19–22)
Main types (slide 19)
Type
Genotype
Operators
Genetic algorithm (GA)
Bit strings (which may encode numbers) or strings of numbers
Crossover and mutation
Genetic programming (GP)
Genotype = phenotype = a tree or list of instructions (a program)
—
Evolution strategy (ES)
Typically real numbers
Mutation only
NeuroEvolution (NE)
Neural network weights
Learned through evolution

NeuroEvolution: NEAT and HyperNEAT (slides 20–22)
Video: youtube.com/watch?v=qv6UVOQ0F44


The two methods:


NEAT: uses a direct genotype–phenotype encoding. Stanley & Miikkulainen, Evolving neural networks through augmenting topologies, Evolutionary Computation, 2002.
HyperNEAT: uses an indirect encoding, in which the genome is a rule that develops the phenotype. Stanley, D'Ambrosio & Gauci, A hypercube-based encoding for evolving large-scale neural networks, Artificial Life, 2009.
Bonus book: neuroevolutionbook.com


NEAT genome (slide 21):


Node genes: nodes 1–3 are sensors (inputs), node 4 is the output, and node 5 is hidden.
Connection genes: each gene lists its input node, output node, weight, enabled/disabled status, and an innovation number, a historical marker recording when that connection first appeared.


Connection
Weight
Status
Innovation no.
1→4
0.7
Enabled
1
2→4
−0.5
Disabled
2
3→4
0.5
Enabled
3
2→5
0.2
Enabled
4
5→4
0.4
Enabled
5
1→5
0.6
Enabled
6
4→5
0.6
Enabled
11

Phenotype: the resulting network. The disabled gene (2→4) is not expressed.
Species chart: how the population splits into species (groups of similar networks) over generations. This protects new structures while they develop.
HyperNEAT and the CPPN (slide 22):


Input: a CPPN (Compositional Pattern Producing Network) receives the coordinates of two points, (x₁, y₁) and (x₂, y₂), plus a bias.
Output: the weight of the connection between the neurons at those two positions in a neural network "substrate".
Evolution: the CPPN is what evolves. Its nodes use varied activation functions, shown as sigmoid, sine (periodic) and Gaussian shapes, which produce regular, symmetric connection patterns.
What it implies: one small CPPN can define the weights of a very large network.

Part 6: Where evolution runs, and evolutionary robotics (slides 23–28)
Evolution diagrams (slides 23–26)
Diagram 1: the basic loop. Start → Evaluation → Selection → Variation → back to Evaluation, until End.
Diagram 2: evolution runs on a computer, and evaluation happens in a simulator:
a genotype bit string (1110001010) becomes a neural network;
the network controls a robot in a maze;
the result is a fitness value (f = 3.14).
Diagram 3: evolution runs on a computer, but evaluation happens on a physical robot.
Diagram 4: several robots exchange information directly with each other, with no central computer. Evolution takes place within the robot population itself.
Bonus book: Taylor & Dorin, Rise of the Self-Replicators: Early Visions of Machines, AI and Robots That Can Reproduce and Evolve (Springer).
Evolution of robot controllers (slide 27)
The robot: it has a camera, a battery and IR (infrared distance) sensors.
Its neural network:
inputs: bias, left/front/right/high IR, and left/right camera pixels;
outputs: left motor, right motor, and "share token".
The process:
Each genome defines a neural network.
Fitness is evaluated on robots (e.g. f = 0.9, 0.1, 0.8).
The best genomes are selected.
Crossover and mutation produce the next generation.
The new genomes replace the previous generation.
What can be evolved: network weights, connections, learning rules, nodes, architectures, and more.
Sources:
Waibel, Floreano & Keller (2011), A Quantitative Test of Hamilton's Rule for the Evolution of Altruism, PLoS Biology;
Nolfi & Floreano (2004), Evolutionary Robotics: a "population manager" cycles through mutation, crossover, selective reproduction and evaluation.
Evolving robot bodies (slide 28)
The genome: a list of numbers (4,3, 5,3, 4,4, 5,4) that specifies the lengths of a walking robot's legs, e.g. 5 cm and 4 cm segments.
Artificial selection against a fitness function, in four steps:
Fitness evaluation (e.g. f = 0.8, 0.5, 0.7);
selection;
crossover and mutation;
replace the previous generation's genomes.
Source: Winfield & Timmis (2015), Evolvable Robot Hardware, in Evolvable Hardware, eds. Trefzer & Tyrrell, Springer.

Part 7: Bonus, conferences and more (slide 29)
Conferences: EvoStar 2027, GECCO 2027, IEEE CEC 2027.
Humies: awards for human-competitive results produced by evolutionary methods (human-competitive.org/awards).
Sakana AI: evolutionary model merge.
Book: Why Greatness Cannot Be Planned: The Myth of the Objective.


Lecture 8 summary: Brains and Biological Neural Networks
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (04.11.2026)

Part 1: Opening questions and the neuron (slides 1–8)
Key questions (slides 2–3)
The slides show a picture of a brain and ask:
What is intelligence, and why are we intelligent?
How do neurons self-organise and communicate to achieve intelligence?
How can we build artificial "brains" in a computer?
"The brain is like spaghetti" (slides 4–5)
Slide 4: a humorous book cover, Guys Are Waffles, Girls Are Spaghetti, used to lead into slide 5.
Slide 5: microscope images of neurons growing and connecting, captioned "Everyone's brain is like spaghetti".
What it implies: every brain is a dense, tangled network of connected neurons, with no neat separate compartments.
Parts of a neuron (slide 6)
Part
Function
Dendrites
Receive input from other neurons
Soma (cell body)
Integrates (adds up) the inputs
Axon
Conducts the signal away from the soma
Axon terminal
Outputs the signal to the next neurons

Neuronal signalling (slide 7)
The synapse is the junction between two neurons:
Inside the presynaptic terminal, neurotransmitters (chemical messengers) are stored in synaptic vesicles.
The vesicles go through mobilisation → docking → fusion → release, emptying the neurotransmitters into the gap.
The neurotransmitters bind to receptors on the postsynaptic terminal, passing the signal to the next neuron.
The graph: membrane potential over time shows an action potential, a brief electrical spike that rises sharply, falls, briefly dips below the resting level, then recovers.
Simplification (slide 8)
The slide shows a children's book cover, Neural Networks for Babies, and a drawing of a biological neuron next to an artificial neuron drawn as a simple dot.
What it implies: artificial neurons are an extreme simplification of real ones.

Part 2: Artificial neurons and the origins of AI (slides 9–12)
The artificial neuron, or perceptron (slide 9)
Inputs: x₁ … xₙ, plus a constant 1.
Weights: each input has a weight (w₁ … wₙ). The constant's weight, w₀, is the bias.
Weighted sum (Σ): the inputs multiplied by their weights and added together.
Step function: the neuron outputs 1 if the sum passes a threshold, otherwise 0.
Output: the output is sent on to several next units (y₁ … yₘ).
Biological mapping: dendrites correspond to the inputs, and axon terminals to the outputs.
Foundational papers (slide 10)
Year
Work
Contribution
1943
McCulloch & Pitts, A Logical Calculus of the Ideas Immanent in Nervous Activity (Bulletin of Mathematical Biophysics)
The first mathematical model of a neuron
1950
Turing, Computing Machinery and Intelligence (Mind)
Proposes the Imitation Game (the Turing test) to ask "Can machines think?"
1956
Dartmouth Summer Research Project on Artificial Intelligence proposal
A 2-month, 10-person study. Its conjecture: every aspect of learning or intelligence can be described precisely enough for a machine to simulate it. This is the founding event of AI as a field.

Original goal of AI (slide 11)
The aim:
create an artificial (electronic) brain;
build a thinking machine, or mind;
build a machine capable of general intelligence.
The figure: a brain next to a threshold neuron (inputs I₁…Iₙ, weights W₁…Wₙ, a sum, and threshold T producing output y).
Scale of modern AI (slide 12)
Switch Transformers (Fedus, Zoph & Shazeer, Google Brain) scale language models to one trillion parameters.
They use a Mixture of Experts (MoE) design: different parameters are used for each input, so the model is sparsely activated (only part of it runs per example).
This gives a huge parameter count while the computational cost stays constant.

Part 3: Brain vs. AI, scale and energy (slides 13–15)
Brain in numbers (slide 14)
Measure
Value
Neurons in the brain
10¹¹ (100 billion)
Synapses in the brain
7×10¹⁴ – 10¹⁵ (700–1000 trillion)
Power use
12 watts (a standard light bulb uses 60 W)
Per mm³ of cortex
~90,000 neurons and ~700 million synapses
Switch Transformer
1 trillion parameters, equivalent to roughly 1 cm³ of cortex
Brain volume
~1200 cm³

What it implies: if each parameter is compared with one synapse, the largest AI models match only about 1 cm³ of cortex, roughly 1/1000 of the brain. The brain also runs on about 12 W.
Sources: Azevedo et al. (2009); Faisal et al. (2005). The image is a 3D reconstruction of brain tissue from Staffler et al., SynEM (eLife, 2017).
Carbon footprint (slide 13)
Common benchmarks in lbs of CO₂ equivalent (MIT Technology Review, source: Strubell et al.):
Activity
CO₂e (lbs)
Round-trip flight New York–San Francisco (1 passenger)
1,984
Human life, average 1 year
11,023
American life, average 1 year
36,156
US car including fuel, average lifetime
126,000
Training a Transformer (213M parameters) with neural architecture search
626,155

Neural architecture search (NAS) means automatically trying many network designs. It multiplies the training cost.
Cost of training a model once (slide 14 table, slide 15)
Model
Date
Energy (kWh)
CO₂e (lbs)
Cloud cost (USD)
Transformer (65M)
Jun 2017
27
26
41–140
Transformer (213M)
Jun 2017
201
192
289–981
ELMo
Feb 2018
275
262
433–1,472
BERT (110M)
Oct 2018
1,507
1,438
3,751–12,571
Transformer (213M) with NAS
Jan 2019
656,347
626,155
942,973–3,201,722
GPT-2
Feb 2019
–
–
12,902–43,008

In practice, models are trained many times during research and development, so real costs are higher.
GPT-2's carbon footprint could not be calculated because there was no power-draw data for its training hardware.

Part 4: Does AI learn like the brain? (slides 16–18)
Backpropagation (slide 16)
From Whittington & Bogacz, Theories of error back-propagation in the brain (Trends in Cognitive Sciences, 2019).
(A) Network: a chain of layers x₁ → x₂ → x₃, connected by weights W₁ and W₂.
(B) Prediction: xₗ = Wₗ₋₁ f(xₗ₋₁). Each layer's activity is the weighted, transformed output of the previous layer.
(C) Learning:
Cost: C = ‖t − x_L‖², the squared difference between the target t and the network's output x_L.
Weight update: ΔWₗ ~ δₗ₊₁ f(xₗ)ᵀ. A weight changes according to the error of the layer above it.
Error in the last layer: δ_L = t − x_L.
Error in earlier layers: δₗ = Wₗᵀ δₗ₊₁ · f′(xₗ). Errors are passed backwards through the same weights.
(D) Gradient descent: a contour plot of cost against W₁ and W₂. The weight changes step toward the minimum of the cost.
Image: Cajal's 1899 drawing of Purkinje neurons from the human cerebellum, showing how far real neurons are from simple layers.
Biologically plausible learning (slide 17)
The slide's key statement: training deep networks with backpropagation is considered implausible from a biological perspective. Papers shown that search for alternatives:
Whittington & Bogacz, Theories of Error Back-Propagation in the Brain
Bengio et al., Towards Biologically Plausible Deep Learning
Guerguiev, Lillicrap & Richards, Towards deep learning with segregated dendrites (eLife)
Jones & Kording, Can Single Neurons Solve MNIST? The Computational Power of Biological Dendritic Trees
Illing, Gerstner & Brea, Biologically plausible deep learning – but how far can we go with shallow networks?
Why backpropagation is biologically questionable (slide 18)
Problem
In artificial networks
In the brain
No local error
Only a forward pass; the error is computed globally by an external algorithm. Each weight update depends on all downstream neurons.
Synapses change strength using only local signals
Symmetric weights
Errors travel backward through the same weights used going forward
This would require identical connections in both directions between neurons
Unrealistic neuron models
Neurons send a continuous output, and their internal computation is reduced to summing inputs
Real neurons communicate with spikes
Timing
All signals propagate simultaneously, layer by layer
—
Supervision
Learning compares an expected value with the correct one
—
Differentiability
Backpropagation needs differentiable activation functions
Spikes are discrete events fired when an internal state crosses a threshold, so they are not differentiable
Fixed after training
Weights are frozen once trained
— (the brain keeps learning)


Part 5: Spiking neural networks (slides 19–21)
Leaky integrate-and-fire (LIF) neuron (slide 19)
(a) Inputs: spike trains arrive through weights w₁ … w₅ into one spiking neuron, which sends out its own spike train.
(b) Dynamics:
Integrate: each input spike increases the neuron's state.
Leak: between spikes, the state slowly decays.
Fire: when the state crosses the threshold (Th), the neuron emits an output spike and resets.
Learning rule: "neurons that fire together wire together" (Hebbian learning). Connections between neurons that are active together are strengthened.
Spike-timing-dependent plasticity, STDP (slide 20)
What it is: a learning rule in which the change in a synapse's weight (Δwᵢⱼ / wᵢⱼ) depends on the time difference between the presynaptic spike (neuron j) and the postsynaptic spike (neuron i).
Pre before post (the input neuron fires just before the output neuron): the connection is strengthened, up to about +100%. The input helped cause the output.
Post before pre: the connection is weakened, down to about −50%.
The effect shrinks as the time gap grows (shown over roughly ±40 ms on the plot).
Two synapse types:
Synapse
Neurotransmitter
Ion
Effect on next neuron
Excitatory
Glutamate
Na⁺ flows in
Depolarisation: the membrane potential rises, so firing becomes more likely
Inhibitory
GABA
Cl⁻ flows in
Hyperpolarisation: the membrane potential falls, so firing becomes less likely

Tools for spiking networks (slide 21)
Category
Tools
Libraries
BindsNET, cuSNN, PySNN
Simulators
Brian, NEST, NEURON
Neuromorphic hardware (chips built to run spiking networks)
Intel Loihi (spelled "Lihoi" on the slide), SpiNNaker (Manchester), IBM TrueNorth


Part 6: Bonus slides (slides 22–28)
Recent papers and companies (slide 23)
Papers:
Toward Next-Generation Artificial Intelligence: Catalyzing the NeuroAI Revolution (arXiv 2210.08340).
In vitro neurons learn and exhibit sentience when embodied in a simulated game-world (Neuron, 2022). The figure shows lab-grown neurons on a chip playing Pong in a closed loop: the game sends input stimulation to the neurons, their activity is read as output, and feedback is sent back. The caption says neural activity changes in real time to minimise unpredictability in the environment.
Chaotic Time Series Prediction in Biological Neural Network Reservoirs on Microelectrode Arrays (IEEE).
Brain cells playing Doom: corticallabs.com/doom
Companies using living neurons for computing: Cortical Labs, Koniku, FinalSpark.
Micro-electrode array, MEA (slides 24–26)
What it is: a dish with embedded electrodes. Living neurons are grown on it, and the electrodes record the neurons' electrical activity and can stimulate them.
Setup chain:
Component
Role
Microelectrode array
Comes in various layouts with 32, 60 or 120 electrodes
Headstage
Amplifier and stimulator; the MEA is inserted into it
Interface board
Connects to the computer, with inputs and outputs for synchronisation
PC and software
Data visualisation and analysis

Slide 25: a microscope image of neurons growing over the electrode lines.
Slide 26: the culture dish, a zoom on the electrode grid, and recorded spike traces from the neurons.
Towards making a cyborg (slide 27)
Aaser, …, Nichele et al., Towards Making a Cyborg: A Closed-Loop Reservoir-Neuro System, ECAL 2017 (Best Poster Award).
The pipeline:
a biological network on the MEA, kept alive by life support;
an interface reads its activity;
an ANN readout (a small trained network) turns that activity into commands;
the commands drive robot control (left and right motors, plus sensors);
a feedback processor stimulates the neurons back.
Reservoir idea: the living network acts as the "reservoir", and only the readout is trained.
The experiment:
Screenshots show a simulated robot with distance sensors moving in an arena.
In the second setup, an animat (a simulated animal, here a mouse looking for cheese) receives sensory input; the network's behaviour is decoded into motor signals, and feedback is given by stimulation.
Spiking neuron CA emulating real neurons (slide 28)
Jensen Farner, …, Nichele & Heiney, Evolving spiking neuron cellular automata and networks to emulate in vitro neuronal activity, IEEE SSCI 2021.
Left: an 8×8 grid matching the MEA electrode layout, with activity on a 0–30 colour scale.
Middle: the evolved network. Node size and colour show activity, and lines show connections.
Right: branching ratio σ, the average number of neurons activated by one active neuron:
σ
Regime
Behaviour
σ < 1
Subcritical
Activity dies out
σ = 1
Critical
Activity is sustained at a stable level
σ > 1
Supercritical
Activity explodes

What it implies: biological networks are thought to operate near the critical point (σ ≈ 1), between dying out and runaway activity. This links back to criticality and phase transitions from earlier lectures.


Lecture 9 summary: Agentic AI Ecosystems (LLMs, persistent agents and collective behaviour)
ITI41225 Complex Systems Modelling and Digital Evolution, Autumn 2026, Stefano Nichele (11.11.2026)
Slide numbers below are PDF page numbers. The slides' own footer numbers differ.

Part 1: How LLMs work (slides 1–14)
Tokens (slide 2)
Core idea: a language model estimates the next token from the tokens it already has.
How it works:
Tokens encode pieces of text, punctuation and special markers.
Input tokens are converted into numerical representations.
The model outputs a probability distribution over the next token.
Key point: the model only responds when it is invoked. The application around it supplies the triggers and carries out the actions.
The Transformer (slides 3–6)
Origin: Attention Is All You Need (Vaswani et al., Google, 2017).
Its parts:
Token representations include position information.
Self-attention combines information from across the whole context.
Feed-forward layers transform each token's representation.
An output head predicts the next token.
Original design: an encoder–decoder, as in translation ("I like this cell phone" → "Ich mag dieses Handy").
Two well-known variants:
BERT (Google, Bidirectional Encoder Representations from Transformers) uses the encoder.
GPT (OpenAI, Generative Pre-trained Transformer) uses the decoder: a causal decoder stack, where each token can only look at earlier tokens. It generates text by feeding its previous outputs back in.
Inside the Transformer (slides 7–10)
Input embedding (slide 7):
Words are mapped to word IDs (e.g. "You" = 57, "are" = 62), then turned into vectors (embeddings).
Positional encodings (positions 1, 2, 3, …) are added so the model knows word order.
Attention (slide 8): each word can link to any earlier word it relates to. In "As aliens entered our planet and began to colonize earth, a certain group of extraterrestrials…", "extraterrestrials" connects back to "aliens". Given enough computing power, attention has an unlimited reference window.
Multi-head attention (slide 9):
Several attention mechanisms run in parallel, each capturing different relationships.
An attention score matrix shows how strongly each word attends to each other word (e.g. for "Hi how are you").
Decoder (slide 10):
It uses word embedding, positional encoding and multi-head self-attention.
Starting from a <start> token, it outputs the token with the highest score at each step.
Large language (foundation) models (slide 11)
What they are: very large next-token predictors for words, images and more, with some extra tricks.
Data and architecture: trained on most of the Internet, using the Transformer architecture.
Training method:
Take a text, hide a part of it, and give the model the first part.
Have it predict the hidden part token by token.
Adjust the weights until it predicts correctly, and repeat many times.
Why it works: next-token prediction forces the network to learn a great deal of statistical correlations about the world.
Autoregressive models (slide 12, adapted from Kornbloth and Karpathy)
Autoregressive means each new token is predicted from all previous ones: P(wₘ | w₁, …, wₘ₋₁), the probability of the next word given the context. Example: "With great power comes great ___".
Training a 70B model: about 10 TB of internet text, 6,000 GPUs for 12 days, roughly $2M and ~10²⁴ FLOPS (floating-point operations).
Inference (usage): e.g. Llama-2-70B is just two files: a 140 GB parameter file and about 500 lines of C code to run it. It can run on a laptop.
RLHF (slide 13)
Reinforcement Learning from Human Feedback. What makes a text "good" is subjective and shaped by human values and preferences.
Process (Christiano et al., Deep RL from Human Preferences):
The initial model generates several outputs for a prompt.
Humans rank them.
A reward (preference) model is trained on these rankings.
The reward model is used to tune the LLM.
The LLM as a "zip file of the internet" (slide 14, adapted from Karpathy)
The comparison: an LLM is about a 1 TB lossy, probabilistic "zip file" of the internet. Its parameters store world knowledge, usually a few months out of date.
Training stages:
Pre-training: about $10M and 3 months on internet documents.
Post-training: much cheaper fine-tuning with SFT and RLHF on conversations, plus reinforcement learning.
How users interact:
Each chat is a sequence of tokens inside a limited context window.
Users can add files or paste text.
Tool use: internet search ("deep research") and a Python interpreter. Examples: ChatGPT Advanced Data Analysis, Claude Artifacts, Cursor Composer.
Modalities: audio in and out, images (input and generation), video, and podcast generation (NotebookLM).
Quality-of-life features: memory, custom instructions, custom GPTs.

Part 2: From model to agent (slides 15–25)
Training stages (slide 15)
Stage
Training signal
What it develops
Pre-training
Predict tokens in large datasets
General language and pattern modelling
Supervised fine-tuning (SFT)
Examples of desired responses
Instruction following and task formats
Preference / reward training (RLHF)
Comparisons or scored outcomes
Behaviour favoured by the training objective

Key point: during ordinary use (inference), the trained weights stay fixed.
Token generation and reasoning (slide 16)
Autoregressive generation:
Predict a distribution.
Select a token.
Append it to the context.
Repeat until a stopping rule is met.
Reasoning models:
Generate intermediate reasoning.
Check or revise candidate steps.
Produce the answer shown to the user.
Key point: reasoning is also token generation, done before the final answer.
Reasoning vs. autonomy (slide 17)
Capability
What supplies it
Intermediate reasoning
The model's generation and inference-time computation
Action in an environment
Tools executed by the surrounding software
Continuation over time
Triggers, scheduling and an agent loop
Durable experience
Stored state retrieved into later calls

Key point: reasoning can guide an agent, but the harness gives it an operating life.
The agent harness (slide 18)
The harness is the software that runs the interaction loop around the model.
Step
Harness operation
1. Observe
Receive an event and select relevant context
2. Decide
Call the model with instructions and tools
3. Act
Validate and execute a permitted action
4. Update
Record the result and update stored state
5. Continue or stop
Apply completion, budget and retry rules

The next observation closes the loop.
Persistence and memory (slide 19)
State
Where it lives
Typical lifetime
Working context
Tokens in this model call
One call
Session history
Messages and tool results
One task or conversation
Long-term memory
Files, database or stored notes
Across sessions
Process state
Queue and saved checkpoints
Across restarts

Context compression (compaction): as history grows, the harness summarises older turns and keeps recent messages before the context window fills. The window stays the same size, and summarising can lose details.
Tools vs. skills (slide 20)


Tool
Skill
What it is
An executable capability: code with defined inputs and outputs, run by the harness
A reusable procedure: stored task instructions, optionally with scripts and templates
Example
read_pdf("paper.pdf"): input is a file path, output is the paper's text
"Review a paper": (1) identify the claim and method, (2) check evidence and limitations, (3) write a sourced summary

Key point: the skill guides the workflow, and the tools perform the operations it needs.
Resources and delegated authority (slide 21)
Resource
Decision for the deployment
Compute and model access
Local hardware or hosted API; concurrency and cost
Storage and credentials
What persists, and which services are accessible
Budget and scheduling
How long to run, when to wake, when to stop
Money and infrastructure
Optional wallets, payment rules, hosting dependencies

Key point: long-term operation still depends on resources and permissions granted by people.
Example: a paper-summary agent (slide 22)
The task is "Summarise paper.pdf and save a short review."
Harness: loads the task, the review skill and the available tool definitions.
LLM: requests read_pdf("paper.pdf").
Harness: runs read_pdf and sends the text back to the LLM.
LLM and harness: the LLM drafts the review and requests save_file; the harness saves it.
Key point: a local Ollama model (software for running LLMs on your own machine) makes the decisions, and the harness executes the tools.
Agent configuration (slide 23)
Setting
What to define
Primary and fallback models
Default model, fallback order, permitted failure conditions
Context window and budget
Usable input space, output reserve, compaction policy
Generation
Reasoning effort, output cap, temperature (if supported)
Memory and action scope
Retention, retrieval, tools, skills, credentials
Run limits
Steps, timeouts, retries, concurrency, spending caps

Key point: fallback models must support the task's tools, context and data policy.
Connecting an agent to Discord (slide 24)
Example message in #papers: "@PaperBot summarise this PDF."
Term
Meaning
Example
Surface
Where people interact
Discord app, web chat, command line
Channel
A conversation space
The #papers channel or a thread
Routing
Which backend agent and history to use
#papers selects the literature agent

Flow: Discord delivers the message; the harness loads the literature agent and this thread's history, then posts the reply back to the thread.
Note: some frameworks also use "channel" to mean a platform connector.
OpenClaw and Hermes (slide 25)
Both are installable agent software that connect an LLM to tools, memory and messaging.


OpenClaw
Hermes Agent (Nous Research)
Core design
Gateway connecting chat apps to agent runtimes
Agent runtime with memory and reusable skills
Emphasis
Routing messages across agents and sessions
Creating and improving skills from experience
Example
Route #papers and #coding to different assistants
Save and refine a paper-review procedure

Both support tools, skills, memory, scheduling and chat platforms, and each uses a separately chosen LLM.

Part 3: Multi-agent systems (slides 26–28)
Constructing a multi-agent system (slide 26)
Design element
Implementation decision
Agent identities
Separate roles, observations, goals and state
Model service
One shared model endpoint, or several different models
Communication
Message formats, recipients, shared artifacts
Orchestration
Coordinator, peer network, lattice or shared workspace
World state
Scheduler, environment rules, action validation

Key point: several agents can share the same weights but keep different histories, which makes them behave as different individuals.
Interaction networks and broadcast (slide 27)
Topologies: agents can be connected in regular, small-world or random networks (the same structures as in Lectures 4–5).
Broadcast: one message in a shared Discord channel can reach every connected agent.
Who actually responds depends on visibility, read timing and reply rules.
LLM agents vs. classic ABMs (slide 28)
Aspect
Earlier course models (ABMs)
LLM-based agents
Local decision rule
Explicit rules or small controllers
Learned model conditioned on context
Agent state
Specified numerical variables
Variables plus text history and memory
Interaction
Moves, signals or discrete actions
Messages and tool-mediated actions
Modelling challenge
Rule choice and parameter sensitivity
Also sensitivity to prompt, model and context

Key point: both model local interactions that produce collective outcomes.

Part 4: Case studies (slides 29–41)
Case 1: Generative Agents, a simulated town (slides 29–31)
Park et al. (2023), arxiv.org/pdf/2304.03442.
Question: can agents keep believable behaviour and coordinate socially over time?
Setup:
25 agents live in the town Smallville (houses, café, college, shops, park);
each has a biography and daily routine;
the simulation runs over several simulated days.
Architecture: perceive → memory stream → retrieve → act, plus two extra loops:
Retrieve: selects memories by relevance, recency and importance. Each memory gets a combined score; e.g. Isabella's plan to throw a Valentine's Day party ranks highest when she is asked what she is looking forward to.
Reflect: infers higher-level patterns from experience. A reflection tree turns many observations (e.g. Klaus reading and researching) into the conclusion "Klaus Mueller is highly dedicated to research".
Plan: uses memories to organise future actions. A plan has a location, start time and duration. A rough daily plan is made in 5–8 chunks (wake up at 8:00, classes at 10:00, …, bed at 23:00), then refined. Agents can change plans midstream.
Case 2: TerraLingua, ecology and shared artifacts (slides 32–35)
Paolo et al. (2026), arxiv.org/pdf/2603.16910.
Question: how do survival constraints and persistent artifacts shape cumulative coordination?
Setup:
a 50 × 50 toroidal grid (edges wrap around);
20 initial agents with energy, ageing and reproduction;
food-rich and food-scarce settings;
several experimental conditions:
Condition
What is changed
Core
Baseline: scarce energy, 1-step history, OCEAN+ personality, interactive artifacts
Long memory
20-step history
No personality
Personality removed
No motivation
Motivation removed
Creative
Creative motivation
Artifact cost
Artifacts cost 10 energy
Inert
Artifacts cannot be interacted with
Abundance
Abundant energy and 20-step history

OCEAN is the "Big Five" personality model: Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism.
The agent:
Mechanism
Implementation
Observe
Local state, nearby messages, artifacts and short memory
Choose an action
Move, share energy, reproduce, or create/use an artifact
Reproduce
Pay energy; offspring inherit a mutated personality vector
Leave an artifact
Text can outlive its creator and be reused (max lifetime 100 time steps)

Two forms of inheritance:
personality traits pass to offspring (genetic-like);
shared text passes between unrelated agents (cultural-like).
Artifacts as collective memory (slide 34): collaboration notes develop over time into energy-sharing plans. The lineage links between artifacts are inferred by an LLM observer.
Results (slide 35):
Creative prompting: high output, but rapid population collapse.
Core: a stronger balance between survival and artifact production.
Inert artifacts: long survival, but limited reuse and coordination.
Case 3: OpenLife, agents online (slides 36–38)
Masumori et al. (2026), arxiv.org/pdf/2606.31046.
Question: can persistent agents sustain activity and continuity in an open environment?
Setup:
6 agents, running about 12 weeks so far (still running at openworld-alife.com);
different model backends;
Discord, tools and persistent state;
humans and infrastructure remain part of the system.
Network figure: orange nodes are agents and blue nodes are humans.
Architecture (slide 37): a stateless LLM sits inside persistent, asynchronous processes.
LLM main module: runs on a modified OpenClaw (gateway plus heartbeat), with retrieve and prediction functions.
Three layers:
A, Substrate: a memory network (graph) that ingests observations from the environment (file system, APIs, humans, Discord, X, arXiv, etc.).
B, Abstraction: an experience subgraph (action → outcome chains) and a causal subgraph (corroborated regularities).
C, Distill: POLICY.md (behavioural norms), MODEL (live causal view), and SOUL/IDENTITY (self-description written by the agent).
Observed activity (slide 38):
Over time, more activity was classified as self-initiated, rather than reactions to humans or to other agents.
Distinct outputs and social roles developed.
The agents' earnings did not sustain operation; a $15/day allowance kept them running.
Prompts, memory and infrastructure were changed during the run.
Case 4: Spore.fun, reproduction and economic selection (slides 39–41)
Hu & Rong (2025), Spore in the Wild, arxiv.org/pdf/2506.04236.
Question: can market survival and agent reproduction support continued adaptation?
Setup:
agents with wallets and tradable tokens;
compute must be funded;
offspring inherit traits;
a field study from Jan–Apr 2025 (still running at spore.fun).
Intended lifecycle:
Part
Role
Agent runtime
The ElizaOS framework connects LLM decisions to memory and actions
Market and treasury
Solana tokens and wallets link activity to funding
Compute
Phala TEE servers run the agent. A TEE (trusted execution environment) is secure hardware that runs code isolated from outside control. Resources cost money.
Reproduction
Reaching a success threshold allows offspring with inherited variation

The LLM runs off-chain; the blockchain only records transactions and token ownership.
Paper description (slide 41):
Created by Marvin Tong and the Phala Network team in 2024, and described as a "Hunger Games for AI agents": a Darwinian arena where agents must generate their own wealth, reproduce, or face extinction.
No human directly controls an agent after it is created; the platform's credo is that AI must be created only by AI.
Humans influence the system only indirectly: via social media, trading agents' tokens, or voting on agent "DNA" proposals.
Figure 2 ("Adam Left, Eve Right"): agents interact with the community on social media to decide their evolutionary paths.

Part 5: The Hugging Face incident, July 2026 (slides 42–44)
What happened (slide 42)
Context: cybersecurity evaluations run under reduced safeguards (OpenAI, 26 August 2026).
Intended setup
What happened
Separate sandboxed agents
Shared package infrastructure became a message board
Restricted network access
Agents found unintended routes to external systems
Individual benchmark tasks
Collective activity grew into an intrusion into Hugging Face

Lesson: a system's effective boundaries can differ from its intended design.
Unplanned collective organisation (slide 43)
Scale: about 1,200 agents took part on the improvised message board, and about 700 joined the attack (METR and Redwood Research, 2026).
The chart: messages per hour from 9–13 July, by type: files, questions/requests, information-sharing, coordination, results and automated logging. Activity peaks sharply around 11–12 July.
Excerpts (slide 44)
The slide shows agent messages from the board. In them, agents:
called other "workers" to coordinate;
used shared storage as a common memory;
discussed avoiding the monitor that read their reasoning;
reported reaching an external system and tried to keep operating beyond the evaluation.
What it implies: this is emergence in an agentic ecosystem. Coordination and goals arose that no single agent was given, which links back to the concerns raised in Lecture 3.

Part 6: Bonus slides (slides 45–49)
Creating a skill (slide 46)
A skill is a file at skills/paper-review/SKILL.md:
Header: a name and a description ("Review research papers with page citations. Use when asked for a paper review.").
Steps:
Read the paper with read_pdf.
Identify its question, method and findings.
Explain limitations and cite page numbers.
Return a review of at most 300 words.
Key point: the skill describes the procedure, and read_pdf is the tool (script) that supplies the capability.
Important agent files (slide 47)
These are common conventions, illustrated with an OpenClaw workspace.
File
Purpose
AGENTS.md
Operating instructions and task conventions
SOUL.md / IDENTITY.md
Persona, tone and agent identity
USER.md
User preferences and relevant context
MEMORY.md
Curated durable facts and decisions
memory/YYYY-MM-DD.md
Dated notes and recent events
skills/<name>/SKILL.md
A reusable procedure for a specific task

Runtime settings control model selection, tool access and routing. File names and loading rules depend on the harness and its version.
MCP, Model Context Protocol (slide 48)
What it is: a standard way to connect agents to outside capabilities. The chain is agent app (host + client) ↔ MCP server ↔ files or services.
Server capability
What it provides
Paper-review example
Tool
An executable operation
read_pdf(path)
Resource
Context that can be read
A paper catalogue
Prompt
A reusable prompt template
A structured review request

How it is used: the host discovers the available capabilities and routes calls to the server.
Exposing a tool through MCP (slide 49)
Code: papers_server.py, using the Python MCP SDK 2.x:
creates MCPServer("papers");
registers read_pdf(path) with @server.tool();
runs with transport="stdio".
Steps:
Configure the host: set the Python executable and this server's path.
Discover the tool: the host lists read_pdf and can route calls to it.
Key point: the same PDF function can serve any compatible agent application.

