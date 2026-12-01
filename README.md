# DFA Maker and Simulator

A Python-based graphical application that allows users to create, validate, visualize, and simulate Deterministic Finite Automata (DFA). The application provides an interactive state diagram and step-by-step simulation to help users understand how a DFA processes input strings and determines whether they are accepted or rejected.

## Features

- **DFA Creation:** Define states, alphabet symbols, start state, and final states.
- **Transition Management:** Enter transitions in the format `source,symbol,target`.
- **DFA Validation:** Automatically checks state names, alphabet symbols, transition validity, duplicate transitions, and missing transitions.
- **State Diagram Visualization:** Automatically generates a graphical DFA diagram using Tkinter Canvas.
- **Interactive Simulation:** Process input strings symbol by symbol.
- **Step-by-Step Navigation:** Move forward and backward through simulation steps.
- **Animated Execution:** Watch the DFA process an input string automatically.
- **Live State Highlighting:** Highlights the current state and active transition.
- **Acceptance/Rejection Detection:** Determines whether an input string is accepted based on the final state.

## Technologies Used

- **Python 3** – Core programming language
- **Tkinter** – Graphical User Interface (GUI)
- **Math Module** – Geometrical calculations for state positioning and transition curves

## Project Structure

```text
DFA-Maker-and-Simulator/
│
├── main.py
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/DFA-Maker-and-Simulator.git
```

### 2. Navigate to the Project Directory

```bash
cd DFA-Maker-and-Simulator
```

### 3. Run the Application

```bash
python main.py
```

**Note:** Python 3 must be installed on your system. Tkinter is generally included with standard Python installations.

## How to Use

### Step 1: Define the DFA

Enter the following information in the application:

- **States:** Comma-separated state names (e.g., `q0,q1,q2`)
- **Alphabet:** Comma-separated symbols (e.g., `0,1`)
- **Start State:** Initial state (e.g., `q0`)
- **Final States:** Accepting states (e.g., `q2`)

### Step 2: Define Transitions

Enter transitions using the following format:

```text
source,symbol,target
```

Example:

```text
q0,0,q0
q0,1,q1
q1,0,q0
q1,1,q1
```

### Step 3: Validate the DFA

Click **Build DFA and Validate**.

The application checks whether the DFA is valid and complete. A valid DFA must have exactly one transition for every state and alphabet symbol.

### Step 4: Enter an Input String

Enter a string to test, such as:

```text
101
```

For multi-character alphabet symbols, separate input tokens using spaces.

### Step 5: Simulate the DFA

Use the following controls:

| Button | Function |
|---|---|
| Start / Restart Simulation | Starts the simulation from the initial state |
| Previous | Moves to the previous simulation step |
| Next | Moves to the next simulation step |
| Run All Animated | Automatically executes the complete simulation |
| Stop Animation | Stops automatic execution |
| Clear Simulation | Clears the current simulation |

## Example

Consider a DFA with:

- States: `q0, q1`
- Alphabet: `0, 1`
- Start State: `q0`
- Final State: `q1`

Transitions:

| Current State | Input | Next State |
|---|---|---|
| q0 | 0 | q0 |
| q0 | 1 | q1 |
| q1 | 0 | q0 |
| q1 | 1 | q1 |

**Test Input:** `101`

Simulation:

```text
q0 --1--> q1
q1 --0--> q0
q0 --1--> q1
```

Final State: `q1`

Result: **ACCEPTED**

The string is accepted because the DFA finishes in a final state.

## DFA Validation Rules

The application verifies:

1. At least one state must be defined.
2. State names must be unique.
3. At least one alphabet symbol must be defined.
4. Alphabet symbols must be unique.
5. The start state must belong to the defined states.
6. All final states must be valid states.
7. Every transition must have a valid source, symbol, and target.
8. Duplicate transitions are not allowed.
9. Every state must have exactly one outgoing transition for each alphabet symbol.

## Learning Outcomes

This project demonstrates practical implementation of important concepts from **Theory of Computation and Automata Theory**, including:

- Deterministic Finite Automata
- States and Alphabets
- Transition Functions
- Initial and Final States
- String Acceptance and Rejection
- DFA Validation
- Graphical Representation of Automata
- Step-by-Step Automata Simulation

## Future Enhancements

- Support for NFA creation and simulation.
- DFA minimization.
- Export DFA diagrams as PNG or PDF.
- Save and load DFA configurations.
- Transition table generation.
- Support for regular expression to DFA conversion.

## Author

**Pushp Sharma**

## License

This project is developed for educational and academic purposes.