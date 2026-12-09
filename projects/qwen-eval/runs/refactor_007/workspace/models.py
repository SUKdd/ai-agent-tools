class Item:
    def __init__(self, name, qty):
        self.name = name
        self.qty = qty

    def label(self):
        return "%s x%d" % (self.name, self.qty)
