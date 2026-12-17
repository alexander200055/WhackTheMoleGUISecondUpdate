# 🔨 Whac-A-Mole (Schiaccia la Talpa)

A desktop arcade game built with Python and **Tkinter**. The game features a main menu, a **3x3 interactive grid** of holes, and a **multithreaded mole-spawning engine** powered by `ThreadPoolExecutor`.

---

## 📂 Project Structure

```text
├── main.py   # Entry point, window configuration, and screen switching logic
└── menu.py   # Active game view, 3x3 grid, and thread-pool mole lifecycle
```

---

## 🔍 What's New: Multithreaded Mole Spawning (`menu.py`)

Below is a line-by-line breakdown of the concurrent logic added to handle independent mole appearances, random durations, and thread-safe UI updates:

### 1. Concurrency Imports
* **`import random`**: Generates random wait intervals, random mole visibility durations, and random hole coordinates `(row, col)`.
* **`import time`**: Allows each worker thread to pause (`time.sleep()`) independently without freezing the GUI or blocking other moles.
* **`import threading`**: Provides `threading.Lock()` to synchronize access to shared game state across threads.
* **`from concurrent.futures import ThreadPoolExecutor`**: Supplies a managed pool of worker threads to run multiple independent mole lifecycles simultaneously.

### 2. Shared State & Thread Synchronization
* **`gioco_attivo = True`**: A boolean flag monitored by all worker threads so they know when to cleanly exit their loops.
* **`buche_occupate = set()`**: A set tracking the `(row, col)` coordinates of holes that currently have an active mole, preventing two moles from spawning in the same spot.
* **`lock = threading.Lock()`**: A mutual exclusion lock ensuring that checking free holes, claiming a hole, and registering player hits happen atomically without race conditions.
* **`pool = ThreadPoolExecutor(max_workers=3)`**: Initializes a pool of **3 independent worker threads**, allowing up to 3 moles to pop up at different times and for different durations.

### 3. Click Detection (`buca_cliccata`)
* **`with lock:`**: Acquires the lock before inspecting `buche_occupate` so a click cannot collide with a background thread updating the same hole.
* **`if (riga, colonna) in buche_occupate:`**: Checks whether a mole is currently visible in the clicked button.
* **`buche_occupate.remove((riga, colonna))`**: Marks the hole as empty so the worker thread knows the mole was already hit.
* **`bottoni[riga][colonna].config(...)`**: Immediately resets the button's appearance back to an empty hole (`"o"`).

### 4. Independent Mole Lifecycle (`ciclo_talpa`)
* **`while gioco_attivo:`**: Keeps the worker thread running continuously until the player exits the game screen.
* **`time.sleep(random.uniform(0.5, 2.0))`**: Pauses the thread for a random delay before attempting to spawn a new mole.
* **`libere = [(r, c) for ... if (r, c) not in buche_occupate]`**: Builds a list of all currently empty holes inside a `with lock:` block.
* **`buca = random.choice(libere)` & `buche_occupate.add(buca)`**: Randomly picks an available hole and reserves it before releasing the lock.
* **`contenitore.after(0, lambda r=r, c=c: mostra_talpa(r, c))`**: Schedules the UI update on Tkinter's main thread (since Tkinter widgets are not thread-safe and must only be modified from the main thread).
* **`time.sleep(random.uniform(0.8, 1.8))`**: Keeps the mole visible (`"T"`) for an independent, randomized duration.
* **`if (r, c) in buche_occupate:`**: Checks after the timer expires if the mole is still unhit; if so, removes it from `buche_occupate` and schedules `nascondi_talpa(r, c)` on the main thread.

### 5. Thread-Safe UI Helpers & Clean Shutdown
* **`mostra_talpa(r, c)` & `nascondi_talpa(r, c)`**: Helper functions executed on the main thread that verify `winfo_exists()` before changing button text and colors between `"T"` (active mole) and `"o"` (empty hole).
* **`esci_dal_gioco()`**: Triggered by the **TORNA AL MENU** button; sets `gioco_attivo = False`, calls `pool.shutdown(wait=False)` to terminate background workers cleanly, and navigates back to `main.py`.
* **`for _ in range(3): pool.submit(ciclo_talpa)`**: Submits 3 independent tasks into the thread pool to start the game.

---

## 🚀 How to Run

1. Make sure **Python 3** is installed on your machine.
2. Clone the repository and navigate into the project folder:
   ```bash
   git clone https://github.com
   cd your-repo-name
   ```
3. Launch the game:
   ```bash
   python main.py
   ```
ps:added comments inside the code for a better and less confusing explenation
