from db import init_db
from ui_main import InventoryApp

def main():
    init_db()
    app = InventoryApp()
    app.mainloop()

if __name__ == "__main__":
    main()
