from pathlib import Path
from perception.capture import get_window
from perception.capture import gameplay_check
import yaml

CONFIG_PATH = Path(__file__).parent / "config" / "minecraft.yaml"

def load_config(path):
    with open(path) as file:
        config = yaml.safe_load(file)
    return config

def main():
    config = load_config(CONFIG_PATH)

    title = config["window"]["title_contains"]
    window = get_window(title)

    if window is None:
        print(f"No window found with title containing '{title}'")
        return

    is_gameplay = gameplay_check(window)

    print("window:", window)
    print("gameplay:", is_gameplay)

if __name__ == "__main__":
    main()