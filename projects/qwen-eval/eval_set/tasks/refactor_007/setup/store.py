class Item:
    def __init__(self, name, qty):
        self.name = name
        self.qty = qty

    def label(self):
        return "%s x%d" % (self.name, self.qty)


class Store:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def total_qty(self):
        return sum(i.qty for i in self.items)
