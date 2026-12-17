import mmap, time

m = mmap.mmap(-1, 1024 * 1024 * 500)

print("mmap done", flush=True)

time.sleep(20)
