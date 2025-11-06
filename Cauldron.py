class HundredYearSoupCauldron:
    def __init__(self, playerLevel: int):
        if not (1 <= playerLevel <= 20):
            raise ValueError("playerLevel must be between 1 and 20.")
        self.playerLevel = playerLevel
        self.ingredients = [None] * 100  # 100-year cauldron
        self.queue_start = 20  # first 20 reserved for playerLevel
        self.queue = []  # stores tuples of (name, bonus, cr, start_index)

    def addIngredient(self, cr: int, name: str, bonus: str):
        """Adds an ingredient using CR to determine how many slots it occupies."""
        if cr <= 0:
            raise ValueError("CR must be a positive integer.")

        used = sum(item[2] for item in self.queue)
        free_space = 100 - self.queue_start - used

        if cr > free_space:
            print(f"Not enough room for {name} (CR {cr}). Need {cr}, have {free_space}.")
            self.makeRoom(cr)

        start_index = self.queue_start + sum(item[2] for item in self.queue)
        for i in range(start_index, start_index + cr):
            self.ingredients[i] = (name, bonus)

        self.queue.append((name, bonus, cr, start_index))
        print(f"Added {name} ({bonus}) occupying {cr} slots.")

    def makeRoom(self, required_space: int):
        """Let user choose to remove oldest or compress oldest ingredient."""
        while True:
            if not self.queue:
                print("No ingredients to remove or compress.")
                break

            oldest_name, oldest_bonus, oldest_cr, start_index = self.queue[0]
            print(f"Oldest ingredient: {oldest_name} (CR {oldest_cr}, {oldest_bonus})")

            choice = input("Make room? (A = remove oldest, B = compress oldest to 1 slot): ").strip().upper()

            if choice == 'A':
                self._remove_by_index(0, shift=True)
                print(f"Removed {oldest_name}.")
            elif choice == 'B':
                for i in range(start_index, start_index + oldest_cr):
                    self.ingredients[i] = None
                self.ingredients[start_index] = (oldest_name, oldest_bonus)
                self.queue[0] = (oldest_name, oldest_bonus, 1, start_index)
                print(f"Compressed {oldest_name} to 1 slot.")
            else:
                print("Invalid choice. Please enter A or B.")
                continue

            used = sum(item[2] for item in self.queue)
            free_space = 100 - self.queue_start - used
            if free_space >= required_space:
                break

    def removeIngredient(self, target):
        """
        Removes an ingredient by name (string) or by index (int).
        Automatically shifts later ingredients forward to fill gaps.
        """
        if isinstance(target, str):  # remove by name
            idxs = [i for i, (n, _, _, _) in enumerate(self.queue) if n == target]
            if not idxs:
                print(f"No ingredient found with name '{target}'.")
                return
            for idx in sorted(idxs, reverse=True):
                self._remove_by_index(idx, shift=True)
            print(f"Removed all ingredients named '{target}'.")

        elif isinstance(target, int):  # remove by index
            if not (0 <= target < 100):
                print(f"Index {target} out of range.")
                return
            entry = self.ingredients[target]
            if entry is None:
                print(f"No ingredient at index {target}.")
                return
            name, bonus = entry
            found = next((i for i, (n, b, _, _) in enumerate(self.queue)
                          if n == name and b == bonus), None)
            if found is not None:
                self._remove_by_index(found, shift=True)
                print(f"Removed ingredient '{name}' ({bonus}).")
            else:
                print(f"Ingredient at index {target} not tracked in queue.")
        else:
            print("Invalid argument type. Must be str (name) or int (index).")

    def _remove_by_index(self, queue_index: int, shift: bool = False):
        """Helper to remove an ingredient by its position in the queue."""
        name, bonus, cr, start_index = self.queue.pop(queue_index)
        # clear its slots
        for i in range(start_index, start_index + cr):
            self.ingredients[i] = None

        if shift and self.queue:
            # recalculate start indices and shift ingredients forward
            current_pos = self.queue_start
            for i, (n, b, c, _) in enumerate(self.queue):
                for j in range(c):
                    self.ingredients[current_pos + j] = (n, b)
                self.queue[i] = (n, b, c, current_pos)
                current_pos += c
            # clear everything beyond used space
            for i in range(current_pos, 100):
                self.ingredients[i] = None

    def getMostRecentIngredient(self):
        """Returns the most recently added ingredient."""
        if not self.queue:
            return None
        name, bonus, cr, start_index = self.queue[-1]
        return {"name": name, "bonus": bonus, "cr": cr, "start_index": start_index}

    def __str__(self):
        """Visualize the cauldron contents."""
        display = [f"{i:02d}: {self.ingredients[i]}" for i in range(100)]
        return "\n".join(display)
