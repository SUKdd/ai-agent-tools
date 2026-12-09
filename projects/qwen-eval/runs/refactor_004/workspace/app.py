from utils import total


def invoice(items):
    return {"total": total(items), "n": len(items)}
