from abc import abstractmethod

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

class Scheduler: 
    jobs : list[Job]
    schedule : list[Job]

    def __init__(self, jobs : list[Job]):
        self.jobs = jobs
        self.schedule = []

    def average_turnaround(self) -> int:
        total_turnaround = 0
        for job in self.schedule:
            total_turnaround += job.turnaround_time()
        return total_turnaround / len(self.schedule)

    def average_response(self) -> int:
        total_response = 0
        for job in self.schedule:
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
            job.start_time.append(current_time)
            job.completion_time = current_time + job.length
            current_time += job.length
        print(self.schedule)

class SJF(Scheduler):
    def __init__(self, jobs : Job):
        super().__init__(jobs)

    def make_schedule(self):
        self.schedule = sorted(self.jobs, key=lambda job: job.length)
        current_time = 0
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

    def _is_schedule_complete(self) -> bool:
        for job in self.jobs:
            if job.completion_time < 0:
                return False
        return True

    def _is_job_complete(self, job : Job) -> bool:
        if (job.repeats * self.time_slice) == job.length or job.completion_time >= 0:
            return True
        else:
            return False

    def _get_next_job(self, time : int) -> Job:
        next_job = self.jobs[(time + 1) % len(self.jobs)]
        if next_job.arrival_time > time  or self._is_job_complete(next_job):
            for job in self.jobs:
                if job.arrival_time <= time and not self._is_job_complete(job):
                    return job        
            return None # if there are no valid jobs
        return next_job

    def make_schedule(self):
        done = False
        time = 0
        self.jobs.sort(key=lambda job: job.arrival_time)
        while not done:
            current_job = self._get_next_job(time)

            if current_job:
                current_job.start_time.append(time)
                self.schedule.append(current_job)
                current_job.repeats += 1
                if self._is_job_complete(current_job):
                    current_job.completion_time = time + self.time_slice

            time += self.time_slice
            done = self._is_schedule_complete()
    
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
    del fifo, sjf, rr, jobs
    print()