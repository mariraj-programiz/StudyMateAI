
from app.memory.long_term_memory import (
    save_memory,
    get_memory,
    get_all_memories
)

print("Saving memory...")

result = save_memory(
    "favourite_language",
    "Java"
)

print("Save result:", result)

print("Retrieving memory...")

memory = get_memory("favourite_language")

print("Favourite language:", memory)

print("All memories:", get_all_memories())
