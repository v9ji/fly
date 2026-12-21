from pathlib import Path
from perception.capture import get_window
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

if __name__ == "__main__":
    main()