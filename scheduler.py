import heapq
from collections import defaultdict

# 1. Define the lists extracted from the Google Spreadsheet
# The keys are the list titles, and the values are the tasks inside them.
raw_lists = {
    'root': [
        'get a job interview', 'succeed in the job interview', 'Java scheduler', 
        'ANC', 'underwear', 'finance', 'other'
    ],
    'get a job interview': [
        'apply', 'portfolio', 'extend CV', 'other'
    ],
    'extend CV': [
        'english', 'java/springBoot certifications', 'projet Kotlin', 'other'
    ],
    'succeed job interview': [
        "l'offre", 'entreprise', 'RH', 'technique', 'logique', 'CEO'
    ],
    'RH': [
        'questions', 'soft skills'
    ],
    'technique': [
        'coder', 'LCM', 'Python', 'CV'
    ],
    'coder': [
        'Java', 'Spring Boot'
    ],
    'CEO': [
        'négociation', 'soft skills'
    ],
    'soft skills': [
        'communiquer régulièrement'
    ],
    'projet Kotlin': [
        'infinite nested list', 'eye care scheduler', 'food planner', 'media sorting spreadsheet'
    ],
    'english': [
        'english listen', 'english speak', 'english write'
    ],
    'english listen': [
        'Gemini discussion', 'vocabulary'
    ]
}

# Mapping specific task names to their corresponding sub-list names 
# (handling slight text differences from the sheet)
sub_list_mapping = {
    'get a job interview': 'get a job interview',
    'succeed in the job interview': 'succeed job interview',
    'extend CV': 'extend CV',
    'RH': 'RH',
    'technique': 'technique',
    'coder': 'coder',
    'CEO': 'CEO',
    'soft skills': 'soft skills',
    'projet Kotlin': 'projet Kotlin',
    'english': 'english',
    'english listen': 'english listen'
}

# 2. Build the task_db and list_db
task_db = {}
list_db = {}

# Populate list_db with equal percentages
for list_name, tasks in raw_lists.items():
    equal_percentage = 100.0 / len(tasks)
    list_db[list_name] = {
        'tasks': [(task_name, equal_percentage) for task_name in tasks]
    }
    
    # Populate task_db with minimum duration 100 and proper sub_list references
    for task_name in tasks:
        if task_name not in task_db:
            task_db[task_name] = {
                'min_duration': 100,
                'sub_list_id': sub_list_mapping.get(task_name, None)
            }

# --- Scheduler Functions (from previous step) ---

def calculate_global_weights(root_list_id, task_db, list_db):
    global_weights = defaultdict(float)
    visited_lists = set()

    def traverse(current_list_id, current_weight):
        if current_list_id in visited_lists:
            raise ValueError(f"Circular dependency detected at list {current_list_id}")
        
        visited_lists.add(current_list_id)
        
        for task_id, percentage in list_db[current_list_id]['tasks']:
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
        duration = task_db[task_id]['min_duration']
        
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
# Execution
# ==========================================
if __name__ == "__main__":
    print("1. Calculating Global Weights from the Spreadsheet Data...\n")
    weights = calculate_global_weights('root', task_db, list_db)
    
    # Sort weights descending for better readability
    sorted_weights = sorted(weights.items(), key=lambda item: item[1], reverse=True)
    for task_id, weight in sorted_weights:
        print(f"Task '{task_id}': {weight*100:.2f}% global allocation")

    print("\n2. Starting Infinite Scheduler (Showing first 15 cycles)...\n")
    scheduler = infinite_scheduler(weights, task_db)
    
    for i in range(15):
        scheduled_task, duration = next(scheduler)
        print(f"Cycle {i+1} | Executing: '{scheduled_task}' for {duration} units.")