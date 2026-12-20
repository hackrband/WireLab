LED_DROP = 2

class Circuit:
    def __init__(self):
        self.wires = []
        self.components = []
        self.pressed = set()
        self.ohms = {}

        # Battery Polarities
        self.plus = (0, 10)
        self.minus = (0, 11)

    # Battery Functions
    def set_battery(self, plus, minus):
        self.plus = plus
        self.minus = minus

    def set_ohms(self, index, value):
        self.ohms[index] = value

    # Calculates the total resistance of the circuit
    def total_ohms(self):
        total = 0
        for i, (kind, a, b) in enumerate(self.components):
            if kind == "resistor":
                total += self.ohms.get(i, 300)
        return total

    # Calculates current
    def current(self, volts):
        if not self.is_complete():
            return 0

        drop = 0
        for kind, a, b in self.components:
            if kind == "led":
                drop += LED_DROP

        usable = volts - drop
        if usable <= 0:
            return 0

        total = self.total_ohms()
        # Saftey for dividing by zero
        if total < 1:
            total = 1
        return usable / total

    def is_complete(self):
        if self.plus is None or self.minus is None:
            return False

        reachable = self.connected_holes(self.plus)
        if self.minus in reachable:
            return True
        else:
            return False

# ----------------------------------------------------------------------

    # Placing components
    def add_component(self, kind, a, b):
        if a == b:
            return False # Doesnt place component
        else:
            self.components.append((kind, a, b))
            return True # Placed component

    # Placing wires
    def add_wire(self, a, b):
        if a == b:
            return False # Doesnt place component
        else:
            self.wires.append((a, b))
            return True # Placed component

    # Clears on command (on click `Clear` button)
    def clear(self):
        self.wires.clear()
        self.components.clear()
        self.pressed.clear()
        self.ohms.clear()

    # Toggles button on click for the `button` component
    def toggle_button(self, index):
        if index in self.pressed:
            self.pressed.remove(index) # Pressed
        else:
            self.pressed.add(index)

    # Takes hole a and returns hole b or vice versa
    # AI assisted
    def strip_of(self, hole):
        col, row = hole

        if row >= 10:
            strip = []
            for c in range(20):
                strip.append((c, row))
            return strip

        if row < 5:
            start = 0
        else:
            start = 5

        strip = []
        for r in range(start, start + 5):
            strip.append((col, r))
        return strip

    # Checks for all connected holes according to hole
    def connected_holes(self, hole):
        found = set()
        to_check = [hole]

        while len(to_check) > 0:
            current = to_check.pop()
            if current in found:
                continue
            found.add(current)

            for h in self.strip_of(current):
                to_check.append(h)

            for a, b in self.wires:
                if a == current:
                    to_check.append(b)
                if b == current:
                    to_check.append(a)

            for i, (kind, a, b) in enumerate(self.components):
                if kind == "button" and i not in self.pressed:
                    continue
                # LED Polarities
                if kind == "led":
                    if a == current:
                        to_check.append(b)
                    continue
                if a == current:
                    to_check.append(b)
                if b == current:
                    to_check.append(a)

        return found

# Simulations
if __name__ == "__main__":

    c = Circuit()
    print(c.add_component("resistor", (3, 2), (5, 2)))
    print(c.components)

    # Returns a list of all holes within a strip (5 pairs)
    print(Circuit().strip_of((3, 7)))

    # Checks for all connected holes according to the pair: (3,5)
    c = Circuit()
    c.add_component("button", (3, 7), (10, 2))
    print(len(c.connected_holes((3, 5))))
    c.toggle_button(0)
    print(len(c.connected_holes((3, 5))))

    # Batteries Func Test
    c = Circuit()
    c.set_battery((3, 7), (10, 2))
    c.add_component("resistor", (3, 7), (10, 2))
    c.add_component("led", (3, 2), (5, 2))
    print(c.is_complete())

