import threading
import random
import time


command = None
condition = threading.Condition()
active_workers = 0


def worker(worker_id):
    global command, active_workers
    with condition:
        active_workers += 1
    while True:
        with condition:
            condition.wait()
            if command == "shutdown":
                print(f"Worker {worker_id} is exiting.")
                active_workers -=1
                condition.notify()
                return
            print(f"Worker {worker_id} received command: {command}")
            condition.notify()


def dispatcher():
    global command, active_workers
    workers = []
    num = 5
    for i in range(num):
        t = threading.Thread(target=worker, args=(i + 1,))
        t.start()
        workers.append(t)

    while True:
        time.sleep(5)
        with condition:
            command = random.choice(["load", "process", "shutdown"])
            print(f"Dispatcher issued command: {command}")
            condition.notify()
            condition.wait()

        if command == "shutdown":
            with condition:
                if active_workers == 0:
                    print("All workers have finished their work.")
                    break

    for w in workers:
        w.join()


if __name__ == "__main__":
    dispatcher_thread = threading.Thread(target=dispatcher)
    dispatcher_thread.start()
    dispatcher_thread.join()
