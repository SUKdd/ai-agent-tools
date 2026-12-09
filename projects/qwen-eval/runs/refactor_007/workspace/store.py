from models import Item


class Store:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def total_qty(self):
        return sum(i.qty for i in self.items)
