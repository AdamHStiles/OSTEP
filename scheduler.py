from abc import ABC, abstractmethod
from collections import deque

class Job:
    job_id : str
    arrival_time : int
    length : int

    start_time: list[int]
    completion_time : int
    repeats : int # number of times repeated in RR 

    
    def __init__(self, job_id, arrival_time, length):
        self.job_id = job_id
        self.arrival_time = arrival_time
        self.length = length

        self.completion_time = -1
        self.repeats = 0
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
        return total_turnaround / len(self.schedule)

    def average_response(self) -> int:
        total_response = 0
        for job in self.jobs:
            total_response += job.response_time()
        return total_response / len(self.schedule)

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
        print(self.schedule)

class SJF(Scheduler):
    def __init__(self, jobs : Job):
        super().__init__(jobs)

    def make_schedule(self):
        self.schedule = sorted(self.jobs, key=lambda job: job.length)
        current_time = self.schedule[0].arrival_time
        for job in self.schedule:
            job.start_time.append(current_time)
            job.completion_time = current_time + job.length
            current_time += job.length
        print(self.schedule)

class RR(Scheduler):
    time_slice : int

    def __init__(self, jobs : list[Job], time_slice: int):
        super().__init__(jobs)
        self.time_slice = time_slice

    def make_schedule(self) -> None:
        arrivals = deque(sorted(self.jobs, key=lambda job: job.arrival_time))
        remaining = {job: job.length for job in jobs}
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
         
def reset_jobs(jobs : list[Job]):
    for job in jobs:
        job.completion_time = -1
        job.repeats = 0
        job.start_time = []

if __name__ == "__main__":
    jobs = [
        Job("jobA", 0, 200),
        Job("jobB", 0, 200),
        Job("jobC", 0, 200),
    ]
    fifo = FIFO(jobs)
    print('FIFO Schedule:')
    fifo.make_schedule()
    print(f"FIFO average turnaround {fifo.average_turnaround()}")
    print(f"FIFO average response {fifo.average_response()}") 
    reset_jobs(jobs) 

    sjf = SJF(jobs)
    print('SJF Schedule:')
    sjf.make_schedule()
    print(f"SJF average turnaround {sjf.average_turnaround()}")
    print(f"SJF average response {sjf.average_response()}") 
    reset_jobs(jobs) 

    rr = RR(jobs, time_slice=10)
    print("RR Schedule") 
    rr.make_schedule()
    print(f"RR Jobs: {rr.jobs}") 

    print(f"RR average turnaround {rr.average_turnaround()}")
    print(f"RR average response {rr.average_response()}") 
    print()