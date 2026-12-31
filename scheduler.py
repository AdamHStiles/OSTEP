from abc import ABC, abstractmethod
from collections import deque
from random import randint

class Job:
    job_id : int
    arrival_time : int
    length : int

    start_time: list[int]
    completion_time : int

    
    def __init__(self, job_id, arrival_time, length):
        self.job_id = job_id
        self.arrival_time = arrival_time
        self.length = length

        self.completion_time = -1
        self.start_time = []

    def __repr__(self):
        return f"{self.job_id}: Started {self.start_time[0]} Copmleted {self.completion_time}"

    # the job must be scheduled before calling these
    def turnaround_time(self) -> int:
        return self.completion_time - self.arrival_time

    def response_time(self) -> int:
        return self.start_time[0] - self.arrival_time

class Scheduler(ABC): 
    jobs : list[Job]
    schedule : list[Job]

    def __init__(self, jobs : list[Job]):
        self.jobs = jobs
        self.schedule = []

    def average_turnaround(self) -> int:
        total_turnaround = 0
        for job in self.jobs:
            total_turnaround += job.turnaround_time()
        return total_turnaround / len(self.jobs)

    def average_response(self) -> int:
        total_response = 0
        for job in self.jobs:
            total_response += job.response_time()
        return total_response / len(self.jobs)

    @abstractmethod
    def make_schedule(self) -> None:
        pass

class FIFO(Scheduler):
    def __init__(self, jobs : Job):
        super().__init__(jobs)

    def make_schedule(self) -> None:
        self.schedule = sorted(self.jobs, key=lambda job: job.arrival_time)
        current_time = 0
        for job in self.schedule:
            current_time = max(current_time, job.arrival_time)
            job.start_time.append(current_time)
            job.completion_time = current_time + job.length
            current_time += job.length

class SJF(Scheduler):
    def __init__(self, jobs : Job):
        super().__init__(jobs)

    def make_schedule(self):
        waiting = list(self.jobs)
        time = 0
        while waiting:
            arrived = [job for job in waiting if job.arrival_time <= time]
            if not arrived: # CPU idle, jump to next
                time = min(job.arrival_time for job in waiting)
                continue
            job = min(arrived, key=lambda job: job.length)
            waiting.remove(job)
            job.start_time.append(time)
            time += job.length
            job.completion_time = time
            self.schedule.append(job)

class RR(Scheduler):
    time_slice : int

    def __init__(self, jobs : list[Job], time_slice: int):
        super().__init__(jobs)
        self.time_slice = time_slice

    def make_schedule(self) -> None:
        arrivals = deque(sorted(self.jobs, key=lambda job: job.arrival_time))
        remaining = {job: job.length for job in self.jobs}
        ready = deque()
        time = 0
        while arrivals or ready:
            if not ready: # CPU idle, jump ot next
                time = max(time, arrivals[0].arrival_time)
            while arrivals and arrivals[0].arrival_time <= time:
                ready.append(arrivals.popleft())

            job = ready.popleft()
            run = min(self.time_slice, remaining[job])
            job.start_time.append(time)
            self.schedule.append(job)
            time += run
            remaining[job] -= run

            while arrivals and arrivals[0].arrival_time <= time:
                ready.append(arrivals.popleft())
            if remaining[job] > 0:
                ready.append(job)
            else: 
                job.completion_time = time
        
    def print_schedule(self):
        repeat_count = {}
        for job in self.schedule:
            if job not in repeat_count:
                repeat_count[job] = 0
            print(f"{job.job_id}: started at {job.start_time[repeat_count[job]]}")
            repeat_count[job] += 1
         
if __name__ == "__main__":
    JOBS = 2_000
    MAX_LENGTH = 1_000
    MAX_ARRIVAL = 1_250_000
    jobs = [Job(id, 
            randint(0, MAX_ARRIVAL), 
            randint(1, MAX_LENGTH))
            for id in range(JOBS)]
    fifo = FIFO(jobs)
    fifo.make_schedule()
    print(f"FIFO Average Turnaround time {fifo.average_turnaround()}")
    print(f"FIFO Average response time {fifo.average_response()}")

    sjf = SJF(jobs)
    sjf.make_schedule()
    print(f"SJF Average Turnaround time {sjf.average_turnaround()}")
    print(f"SJF Average Response time {sjf.average_response()}")

    rr = RR(jobs, time_slice=25)
    rr.make_schedule()
    print(f"RR Average turnaround time {rr.average_turnaround()}")
    print(f"RR Average response time {rr.average_response()}")
