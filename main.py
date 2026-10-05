from ui.timer_widget import MicroRoutineApp

def main():
    app = MicroRoutineApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()
