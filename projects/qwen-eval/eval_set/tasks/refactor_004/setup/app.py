from utils import calc_total


def invoice(items):
    return {"total": calc_total(items), "n": len(items)}
