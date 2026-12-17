# Import Tkinter for building the graphical user interface
import tkinter as tk
# Import random to generate unpredictable spawn delays, durations, and hole choices
import random
# Import time so worker threads can pause/sleep independently
import time
# Import threading for thread synchronization (Lock)
import threading
# Import ThreadPoolExecutor to manage a pool of independent worker threads
from concurrent.futures import ThreadPoolExecutor

def avvia_schermata_gioco(contenitore, torna_al_menu):
    """Initializes and runs the active Whac-A-Mole game screen."""

    # Flag used to signal all worker threads when the game ends or the user exits
    gioco_attivo = True
    # Set storing (row, col) tuples of holes that currently have an active mole
    buche_occupate = set()
    # Mutual exclusion lock to prevent race conditions when reading/writing buche_occupate
    lock = threading.Lock()

    # Create a pool of 3 independent worker threads (allows up to 3 moles at once)
    pool = ThreadPoolExecutor(max_workers=3)

    # Display the header label at the top of the game screen
    tk.Label(
        contenitore, text="Partita in corso!",
        font=("Courier", 20), fg="#a6e3a1", bg="#1e1e2e"
    ).pack(pady=15)

    # Create a dedicated sub-frame so we can use .grid() without conflicting with .pack()
    griglia_frame = tk.Frame(contenitore, bg= "#1e1e2e")
    griglia_frame.pack(pady=10)

    # 2D list to store references to all 9 button widgets: bottoni[row][col]
    bottoni = []

    def buca_cliccata(riga, colonna):
        """Handles player clicks on a specific hole at (riga, colonna)."""

        # Acquire the lock before checking or modifying shared hole state
        with lock:

            # Verify if a mole is currently active in the clicked hole
            if (riga, colonna) in buche_occupate:
                # Remove the hole from the occupied set so the worker knows it was hit
                buche_occupate.remove((riga, colonna))
                print(f"presa talpa in ({riga}, {colonna})!")
                # Immediately reset the button back to an empty hole appearance
                bottoni[riga][colonna].config(text="🕳️", bg="#313244", fg="#cdd6f4")

    # Build the 3x3 grid of hole buttons
    for riga in range(3):

        fila_bottoni = [] # Temporary list for the current row's buttons
        for colonna in range(3):
            # Create an individual hole button
            btn = tk.Button(
                griglia_frame,
                text="🕳️", # Default text representing an empty hole
                font=("Courier", 20),
                width = 4,
                height = 1,
                bg="#313244", # Dark background for empty hole
                fg="#cdd6f4", # Light text color
                bd=0, # Remove default button border

                # Bind click event with default args (r=riga, c=colonna) to lock current coordinates
                command=lambda r=riga, c=colonna: buca_cliccata(r, c)
            )

            # Place the button in the grid at its corresponding row and column
            btn.grid(row=riga, column=colonna, padx=8, pady=8)
            fila_bottoni.append(btn)

        # Add the completed row of 3 buttons to the 2D matrix
        bottoni.append(fila_bottoni)

    def ciclo_talpa():
        """Lifecycle loop executed independently by each thread in the pool."""

        while gioco_attivo:

            # Wait a random interval before attempting to spawn a new mole

            time.sleep(random.uniform(0.5, 2.0))

            # Stop immediately if the player exited while the thread was sleeping
            if not gioco_attivo:
                break

            # Select a free hole in a thread-safe manner
            buca = None
            with lock:
                # Find all (row, col) coordinates not currently occupied by another mole
                libere = [
                    (r, c) for r in range(3) for c in range(3)
                    if (r, c) not in buche_occupate
                ]

                # If at least one hole is available, pick one at random and mark it occupied
                if libere:
                    buca = random.choice(libere)
                    buche_occupate.add(buca)

            # Proceed only if this thread successfully claimed a free hole
            if buca is not None:
                r, c = buca
                # Schedule UI update on Tkinter's main thread (Tkinter is not thread-safe)
                contenitore.after(0, lambda r=r, c=c: mostra_talpa(r,c))

                # Keep the mole visible for a random duration between 0.8 and 1.8 seconds
                time.sleep(random.uniform(0.8, 1.8))

                # After the duration expires, hide the mole if the player hasn't hit it yet
                with lock:
                    if (r, c) in buche_occupate:
                        buche_occupate.remove((r, c))
                        # Schedule UI reset on the main thread if the game is still running
                        if gioco_attivo:
                            contenitore.after(0, lambda r=r, c=c: nascondi_talpa(r, c))

    def mostra_talpa(r, c):
        """Updates a button on the main thread to display an active mole ('🦫')."""
        # Ensure the game is still active and the widget hasn't been destroyed
        if gioco_attivo and bottoni[r][c].winfo_exists():
            bottoni[r][c].config(text="🦫", bg="#313244", fg="#1e1e2e")

    def nascondi_talpa(r, c):
        """Resets a button on the main thread back to an empty hole ('🕳️')."""
        # Ensure the game is still active and the widget hasn't been destroyed
        if gioco_attivo and bottoni [r][c].winfo_exists():
            bottoni[r][c].config(text="🕳️", bg="#313244", fg="#cdd6f4")

    def esci_dal_gioco():
        """Cleanly stops all worker threads and returns to the main menu."""
        nonlocal gioco_attivo
        gioco_attivo = False # Signal all thread loops to terminate
        pool.shutdown(wait=False) # Shut down the thread pool without blocking the UI
        torna_al_menu # Navigate back to the main menu screen

    # Create and place the Back to Menu button at the bottom of the screen
    tk.Button(
        contenitore, text="TORNA AL MENU", font=("Courier", 12),command=torna_al_menu,
        bg="#313244", fg="#cdd6f4",bd= 0, pady=8, padx=15
    ).pack(pady=20)

    # Submit 3 independent mole lifecycle tasks to the thread pool
    for _ in range(3):
        pool.submit(ciclo_talpa)