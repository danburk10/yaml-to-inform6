#!/usr/bin/env python3

import yaml
import sys

# Direction map from YAML to Inform6
DIR_MAP = {
    "north": "n_to",
    "south": "s_to",
    "east": "e_to",
    "west": "w_to",
    "up": "u_to",
    "down": "d_to"
}

# Allowed fields we know how to handle
KNOWN_ROOM_FIELDS = {"name", "description", "exits", "items", "flags"}
KNOWN_ITEM_FIELDS = {"name", "description", "location", "properties"}

def warn(msg):
    print(f"[WARN] {msg}", file=sys.stderr)

def load_yaml(path):
    with open(path, 'r') as f:
        return yaml.safe_load(f)

def generate_header(game):
    game_name = game.get("name", "Untitled Game")
    author = game.get("author", "Unknown Author")
    return f'''Constant Story "{game_name}";
Constant Headline "by {author}";
'''

def generate_room(name, room):
    lines = []
    iname = room.get("name", name)
    desc = room.get("description", "You see nothing special.")
    desc = desc.strip();

    lines.append(f'Object {name} "{iname}"')
    lines.append("  with")
    lines.append(f'      description "{desc}",')

    # Handle exits
    exits = room.get("exits", {})
    for direction, target in exits.items():
        if direction in DIR_MAP:
            lines.append(f"      {DIR_MAP[direction]} {target},")

        else:
            warn(f"Unhandled exit direction '{direction}' in room '{name}'")

    lines.append("  has light;")
    return "\n".join(lines)

def generate_item(name, item):
    iname = item.get("name", name)
    desc = item.get("description", "It's unremarkable.")
    desc = desc.strip();
    location = item.get("location", None)

    lines = []
    lines.append(f'Object {name} "{iname}"')
    lines.append("  with")
    lines.append(f'      description "{desc}",')
    lines.append("  has portable;")

    if location:
        lines.append(f"{name}.location = {location};")
    else:
        warn(f"Item '{name}' is missing a 'location'")

    return "\n".join(lines)

def detect_unhandled(obj, known_fields, obj_name):
    for key in obj.keys():
        if key not in known_fields:
            warn(f"In {obj_name}: Unhandled field '{key}'")

def generate_inform6(data):
    output = []

    # Header
    if "game" in data:
        output.append(generate_header(data["game"]))

    # Rooms
    rooms = data.get("rooms", {})
    for name, room in rooms.items():
        detect_unhandled(room, KNOWN_ROOM_FIELDS, f"room {name}")
        output.append(generate_room(name, room))
        output.append("")  # spacing

    # Items
    items = data.get("items", {})
    for name, item in items.items():
        detect_unhandled(item, KNOWN_ITEM_FIELDS, f"item {name}")
        output.append(generate_item(name, item))
        output.append("")

    return "\n".join(output)

def main():
    if len(sys.argv) < 2:
        print("Usage: yaml_to_inform6.py <map.yaml>")
        sys.exit(1)

    data = load_yaml(sys.argv[1])
    code = generate_inform6(data)
    print(code)

if __name__ == "__main__":
    main()
