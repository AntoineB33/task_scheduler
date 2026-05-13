import heapq
from collections import defaultdict

# ==========================================
# 1. Mirrored Database
# ==========================================

task_db = {
    # --- Root level tasks ---
    "get a job interview": {"min_duration": 100, "sub_list_id": "get a job interview"},
    "succeed in the job interview": {"min_duration": 100, "sub_list_id": "succeed in the job interview"},
    "Java scheduler": {"min_duration": 100, "sub_list_id": None},
    "ANC": {"min_duration": 100, "sub_list_id": None},
    "underwear": {"min_duration": 100, "sub_list_id": None},
    "finance": {"min_duration": 100, "sub_list_id": None},
    "other": {"min_duration": 100, "sub_list_id": None},
    
    # --- get a job interview ---
    "apply": {"min_duration": 100, "sub_list_id": None},
    "portfolio": {"min_duration": 100, "sub_list_id": None},
    "extend CV": {"min_duration": 100, "sub_list_id": "extend CV"},
    
    # --- extend CV ---
    "english": {"min_duration": 100, "sub_list_id": "english"},
    "java/springBoot certifications": {"min_duration": 100, "sub_list_id": None},
    "projet Kotlin": {"min_duration": 100, "sub_list_id": "projet Kotlin"},
    
    # --- succeed in the job interview ---
    "l'offre": {"min_duration": 100, "sub_list_id": None},
    "entreprise": {"min_duration": 100, "sub_list_id": None},
    "RH": {"min_duration": 100, "sub_list_id": "RH"},
    "technique": {"min_duration": 100, "sub_list_id": "technique"},
    "logique": {"min_duration": 100, "sub_list_id": None},
    "CEO": {"min_duration": 100, "sub_list_id": "CEO"},
    
    # --- RH ---
    "questions": {"min_duration": 100, "sub_list_id": None},
    "soft skills": {"min_duration": 100, "sub_list_id": "soft skills"},
    
    # --- technique ---
    "coder": {"min_duration": 100, "sub_list_id": "coder"},
    "LCM": {"min_duration": 100, "sub_list_id": None},
    "Python": {"min_duration": 100, "sub_list_id": None},
    "CV": {"min_duration": 100, "sub_list_id": None},
    
    # --- coder ---
    "Java": {"min_duration": 100, "sub_list_id": None},
    "Spring Boot": {"min_duration": 100, "sub_list_id": None},
    
    # --- CEO ---
    "négociation": {"min_duration": 100, "sub_list_id": None},
    
    # --- soft skills ---
    "communiquer régulièrement": {"min_duration": 100, "sub_list_id": None},
    
    # --- projet Kotlin ---
    "infinite nested list": {"min_duration": 100, "sub_list_id": None},
    "eye care scheduler": {"min_duration": 100, "sub_list_id": None},
    "food planner": {"min_duration": 100, "sub_list_id": None},
    "media sorting spreadsheet": {"min_duration": 100, "sub_list_id": None},
    
    # --- english ---
    "english listen": {"min_duration": 100, "sub_list_id": "english listen"},
    "english speak": {"min_duration": 100, "sub_list_id": None},
    "english write": {"min_duration": 100, "sub_list_id": None},
    
    # --- english listen ---
    "Gemini discussion": {"min_duration": 100, "sub_list_id": None},
    "vocabulary": {"min_duration": 100, "sub_list_id": None}
}

list_db = {
    "root": {
        "decrease_factor": 0.75,
        "tasks": [
            "get a job interview", "succeed in the job interview", 
            "Java scheduler", "ANC", "underwear", "finance", "other"
        ]
    },
    "get a job interview": {
        # Using a decrease factor of 0.75. 
        # 'apply' gets the most time, 'portfolio' gets 75% of 'apply', etc.
        "decrease_factor": 0.75,
        "tasks": ["apply", "portfolio", "extend CV", "other"]
    },
    "extend CV": {
        # Decrease factor of 0.5. Each item is half as important as the previous.
        "decrease_factor": 0.5,
        "tasks": ["java/springBoot certifications", "projet Kotlin", "english", "other"]
    },
    "succeed in the job interview": {
        # Explicit Tuples are still supported!
        "tasks": [
            ("l'offre", 16.666),
            ("entreprise", 16.666),
            ("RH", 16.666),
            ("technique", 16.666),
            ("logique", 16.666),
            ("CEO", 16.67)
        ]
    },
    "RH": {
        "tasks": ["questions", "soft skills"] # Equals 50/50 automatically
    },
    "technique": {
        "decrease_factor": 0.8,
        "tasks": ["coder", "LCM", "Python", "CV"]
    },
    "coder": {
        "tasks": ["Java", "Spring Boot"]
    },
    "CEO": {
        "tasks": ["négociation", "soft skills"]
    },
    "soft skills": {
        "tasks": ["communiquer régulièrement"] # 100% automatically
    },
    "projet Kotlin": {
        "tasks": ["infinite nested list", "eye care scheduler", "food planner", "media sorting spreadsheet"]
    },
    "english": {
        "tasks": ["english listen", "english speak", "english write"]
    },
    "english listen": {
        "tasks": ["Gemini discussion", "vocabulary"]
    }
}

# ==========================================
# 2. Scheduler Engine
# ==========================================

def calculate_global_weights(root_list_id, task_db, list_db):
    global_weights = defaultdict(float)
    visited_lists = set()

    def traverse(current_list_id, current_weight):
        if current_list_id in visited_lists:
            raise ValueError(f"Circular dependency detected at list {current_list_id}")
        
        visited_lists.add(current_list_id)
        
        list_data = list_db[current_list_id]
        tasks_entry = list_data.get('tasks', [])
        
        if not tasks_entry:
            parsed_tasks = []
            
        # 1. Determine if we are using explicit tuples or implicit strings
        elif isinstance(tasks_entry[0], str):
            factor = list_data.get('decrease_factor', 1.0)
            n = len(tasks_entry)
            
            if factor == 1.0:
                # Equal distribution
                fractions = [1.0 / n] * n
            else:
                # Geometric progression sum: (1 - r^n) / (1 - r)
                total_sum = (1 - factor**n) / (1 - factor)
                fractions = [(factor**i) / total_sum for i in range(n)]
                
            # Combine the task IDs with their calculated percentages
            parsed_tasks = [(task_id, fraction * 100) for task_id, fraction in zip(tasks_entry, fractions)]
            
        else:
            # Explicit tuples provided: (task_id, percentage)
            parsed_tasks = tasks_entry

        # 2. Process the calculated list
        for task_id, percentage in parsed_tasks:
            task = task_db[task_id]
            task_weight = current_weight * (percentage / 100.0)
            
            if task['sub_list_id'] is not None:
                traverse(task['sub_list_id'], task_weight)
            else:
                global_weights[task_id] += task_weight
                
        visited_lists.remove(current_list_id)

    traverse(root_list_id, 1.0)
    return global_weights

def infinite_scheduler(global_weights, task_db):
    pq = []
    for task_id, weight in global_weights.items():
        if weight > 0:
            heapq.heappush(pq, (0.0, task_id))

    iteration_count = 0
    while True:
        virtual_time, task_id = heapq.heappop(pq)
        
        task = task_db[task_id]
        duration = task['min_duration']
        
        yield task_id, duration
        
        time_increment = duration / global_weights[task_id]
        heapq.heappush(pq, (virtual_time + time_increment, task_id))
        
        iteration_count += 1
        if iteration_count >= 1000:
            min_vtime = pq[0][0]
            pq = [(v - min_vtime, t_id) for v, t_id in pq]
            heapq.heapify(pq)
            iteration_count = 0

# ==========================================
# 3. Execution
# ==========================================

if __name__ == "__main__":
    print("1. Calculating Global Weights...")
    weights = calculate_global_weights('root', task_db, list_db)
    
    for task_id, weight in sorted(weights.items(), key=lambda x: x[1], reverse=True):
        print(f"Task '{task_id}': {weight*100:05.2f}% global allocation")

    print("\n2. Starting Infinite Scheduler (Showing first 15 cycles)...")
    scheduler = infinite_scheduler(weights, task_db)
    
    for i in range(15):
        scheduled_task, duration = next(scheduler)
        print(f"Cycle {i+1:02d}: Executing [{scheduled_task}] for {duration} units of time.")