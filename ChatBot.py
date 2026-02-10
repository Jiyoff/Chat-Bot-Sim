import customtkinter as ctk

# --- 1. STARTING PROMPTS ---
START_PROMPTS = {
    "ACTING RATIONALLY": "Awaiting input. Define current environmental state to calculate optimal path.",
    "ACTING HUMANLY": "Hey there! I'm ready to help out. How does the room look to you right now?",
    "THINKING RATIONALLY": "System Ready. Input required: Is the variable 'Room_State' equal to Dirty or Clean?",
    "THINKING HUMANLY": "I'm trying to focus, but I feel like the environment is affecting my mood. Is it messy in here?"
}

# --- 2. REACTION TO STATUS ---
REACTIONS = {
    "ACTING RATIONALLY": {"Dirty": "Efficiency compromised. Cleaning immediately.", "Clean": "Optimal state confirmed."},
    "ACTING HUMANLY": {"Dirty": "Yikes! Don't worry, I'll help you tidy up.", "Clean": "Wow, looks great! Let's get to work!"},
    "THINKING RATIONALLY": {"Dirty": "Premise: Dirty. Conclusion: Clean.", "Clean": "Premise: Clean. Conclusion: Wait."},
    "THINKING HUMANLY": {"Dirty": " Ugh, clutter stresses me out. I need to organize this space.", "Clean": "(Inner Monologue) My mind feels clear when the floor is clean."}
}

# --- 3. THE DETAILED PROCESS (This is what you asked for) ---
TASK_PROCESS = {
    "ACTING RATIONALLY": {
        "Laundry": "Sorting by color... Water temp set to 30°C... Centrifuge active...",
        "Dishes": "Scanning surface area... Applying solvent... High-pressure rinse initiated..."
    },
    "ACTING HUMANLY": {
        "Laundry": "Throwing these in! *Whistles* pouring the soap... pressing the button!",
        "Dishes": "Scrub-a-dub-dub! Getting all the grease off... rinsing... and drying!"
    },
    "THINKING RATIONALLY": {
        "Laundry": "Step 1: load_drum(). Step 2: add_detergent(). Step 3: execute_cycle().",
        "Dishes": "Step 1: Locate Sink. Step 2: Apply Soap. Step 3: Agitate. Step 4: Rinse."
    },
    "THINKING HUMANLY": {
        "Laundry": "Okay, walking to the machine. Opening the heavy door. Measuring the soap carefully... watching it spin. Hypnotic.",
        "Dishes": "Walking to the sink... grabbing the sponge. Putting soap on it. Scrubbing in circles... rinsing the bubbles. Drying off. Done."
    }
}

# --- 4. COMPLETION MESSAGE ---
TASK_COMPLETE = {
    "ACTING RATIONALLY": "Operation successful. Efficiency +10%.",
    "ACTING HUMANLY": "All done! Smells fresh in here now!",
    "THINKING RATIONALLY": "Action Complete. State updated to 'Clean'.",
    "THINKING HUMANLY": "I got a little distracted, but I finished. It feels good to be done."
}

TRANSITIONS = {
    "ACTING RATIONALLY": ["Priority check: Laundry or Dishes?", "One task remaining. Proceed."],
    "ACTING HUMANLY": ["What should we tackle first? Laundry or Dishes?", "One down! Knock out the last one?"],
    "THINKING RATIONALLY": ["Primary loop done. Secondary: [Laundry] or [Dishes].", "Task logged. Final sequence."],
    "THINKING HUMANLY": ["Should I channel my energy into Laundry or Dishes?", "Productive. One left."]
}

class HouseworkAIApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AI Logic Simulator")
        self.geometry("1000x850")
        ctk.set_appearance_mode("light")
        
        self.current_mode = "ACTING RATIONALLY"
        self.completed_tasks = []
        self.room_status_memory = "Dirty"

        # Main Layout
        self.main_container = ctk.CTkFrame(self, corner_radius=30, fg_color="#F2F2F2", border_width=1)
        self.main_container.pack(padx=30, pady=20, fill="both", expand=True)

        self.header = ctk.CTkLabel(self.main_container, text="AI Logic Simulator", font=("Century Gothic", 26, "bold"), text_color="#333333")
        self.header.pack(pady=(20, 5))

        # Nav
        self.nav_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.nav_frame.pack(fill="x", padx=20, pady=20)
        
        self.btns = {}
        for m_name in ["ACTING RATIONALLY", "ACTING HUMANLY", "THINKING RATIONALLY", "THINKING HUMANLY"]:
            btn = ctk.CTkButton(self.nav_frame, text=m_name, width=160, height=40, corner_radius=8,
                                 fg_color="#D1D1D1", text_color="black", font=("Helvetica", 11, "bold"),
                                 command=lambda m=m_name: self.change_logic(m))
            btn.pack(side="left", expand=True, padx=5)
            self.btns[m_name] = btn

        self.chat_frame = ctk.CTkScrollableFrame(self.main_container, corner_radius=25, fg_color="#FFFFFF", border_width=1)
        self.chat_frame.pack(padx=30, pady=(10, 20), fill="both", expand=True)

        self.action_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.action_frame.pack(side="bottom", pady=25)

        self.change_logic("ACTING RATIONALLY")

    def change_logic(self, new_mode):
        self.current_mode = new_mode
        for name, btn in self.btns.items():
            btn.configure(fg_color="#3B8ED0" if name == new_mode else "#D1D1D1", 
                          text_color="white" if name == new_mode else "black")
        self.reset_chat()
        self.run_start()

    def reset_chat(self):
        for widget in self.chat_frame.winfo_children(): widget.destroy()
        self.completed_tasks = []

    def run_start(self):
        self.ai_speak(START_PROMPTS[self.current_mode])
        self.update_buttons(["IT'S DIRTY", "IT'S CLEAN"], 
                           [lambda: self.trigger_reaction("Dirty"), lambda: self.trigger_reaction("Clean")])

    def trigger_reaction(self, status):
        self.room_status_memory = status
        self.user_speak(f"The room is {status}.")
        self.ai_speak(REACTIONS[self.current_mode][status])
        self.after(600, self.offer_tasks)

    def offer_tasks(self):
        prompt = TRANSITIONS[self.current_mode][len(self.completed_tasks)]
        self.ai_speak(prompt)
        
        opts, cmds = [], []
        if "Laundry" not in self.completed_tasks:
            opts.append("DO LAUNDRY")
            cmds.append(lambda: self.perform_task("Laundry"))
        if "Dishes" not in self.completed_tasks:
            opts.append("WASH DISHES")
            cmds.append(lambda: self.perform_task("Dishes"))
        
        self.update_buttons(opts, cmds)

    def perform_task(self, task):
        self.user_speak(f"Let's do the {task}.")
        self.completed_tasks.append(task)
        
        # 1. SHOW THE PROCESS (Thinking Humanly shows steps)
        process_text = TASK_PROCESS[self.current_mode][task]
        self.ai_speak(process_text)
        
        # 2. WAIT, THEN SHOW COMPLETION
        self.after(1500, lambda: self.finish_task_step())

    def finish_task_step(self):
        # Show the "Done" message
        done_text = TASK_COMPLETE[self.current_mode]
        self.ai_speak(done_text)
        
        if len(self.completed_tasks) < 2:
            self.after(600, self.offer_tasks)
        else:
            final = "System Standby." if "RATIONALLY" in self.current_mode else "Time to relax!"
            self.after(600, lambda: self.ai_speak(final))
            self.update_buttons(["RESTART"], [lambda: self.change_logic(self.current_mode)])

    # --- UI HELPERS ---
    def ai_speak(self, text):
        self.after(10, lambda: self._render_bubble(text, "w", "#EBEBEB", "#222222"))

    def user_speak(self, text):
        self._render_bubble(text, "e", "#3B8ED0", "white")

    def _render_bubble(self, text, side, bg, fg):
        container = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        container.pack(fill="x", pady=5)
        bubble = ctk.CTkLabel(container, text=text, fg_color=bg, text_color=fg, 
                              corner_radius=15, padx=20, pady=12, font=("Helvetica", 13), wraplength=450, justify="left")
        bubble.pack(anchor=side, padx=10)
        self.chat_frame._parent_canvas.yview_moveto(1.0)

    def update_buttons(self, options, calls):
        for w in self.action_frame.winfo_children(): w.destroy()
        for i, txt in enumerate(options):
            b = ctk.CTkButton(self.action_frame, text=txt, width=190, height=50, corner_radius=25, 
                              fg_color="#FFFFFF", border_width=2, border_color="#3B8ED0", 
                              text_color="#3B8ED0", font=("Helvetica", 13, "bold"), command=calls[i])
            b.pack(side="left", padx=10)

if __name__ == "__main__":
    app = HouseworkAIApp()
    app.mainloop()