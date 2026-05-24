import concurrent.futures
import random
from settings.config import pincodes
import queue

# %%

result = queue.Queue()

# %%


def test_func(pincode):
    pincode = int(pincode)
    t = random.randint(pincode, pincode + 10)
    for i in range(t):
        result.put(i)

    print(f"killing thread for {pincode}")


# %%

with concurrent.futures.ThreadPoolExecutor(max_workers=len(pincodes)) as executor:
    executor.map(test_func, pincodes)


# %%

print(list(result.queue))
