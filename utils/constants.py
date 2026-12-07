STATIC_CHEAT_SHEETS = {
    # Practice-only topic, added for the pilot so people without a computer
    # science background can take part. Everything here is answerable inside
    # the 10-15 second question timer, which is what rules out the
    # multi-minute problems this subject usually means.
    'qa': {
        'title': 'Quantitative Aptitude Rapid Revision',
        'estimated_minutes': 4,
        'core': [
            'Percentage change: new minus old, over old, times 100.',
            'Ratios share a total: split it in the ratio\'s parts, not evenly.',
            'Average = total divided by count; adding a value above the average raises it.',
            'Speed = distance over time; keep units consistent before dividing.',
            'Simple interest is linear; compound interest is not.'
        ],
        'pitfalls': [
            'A 20% rise then a 20% fall does not return to the original number.',
            'Averaging two speeds is wrong unless the times are equal.',
            'Percentage OF a number and percentage MORE THAN a number differ.',
            'Ratio 2:3 means five parts in total, not two or three.'
        ],
        'drills': [
            'Take 15% of a number in your head by halving 10% and adding it.',
            'Convert three fractions to percentages without writing anything down.',
            'Given a ratio and a total, find both parts in under ten seconds.'
        ]
    },
    'lr': {
        'title': 'Logical Reasoning Rapid Revision',
        'estimated_minutes': 4,
        'core': [
            'Series: write the gaps between terms first; if the terms go up and down, split them into two series.',
            'Letters: A = 1 to Z = 26. Remember EJOTY (5, 10, 15, 20, 25); opposite letters add up to 27.',
            'Codes: write the word above its code and find each letter\'s shift.',
            'Directions: right turns go clockwise from the way the person faces, not from the page.',
            'Ranks: total = rank from one end + rank from the other end - 1.'
        ],
        'pitfalls': [
            'Taking a gender from a name: only words such as he, son or sister fix it.',
            'Using your own left and right instead of the seated person\'s.',
            'Checking a rule on two terms and not on all of them.',
            'Picking an odd one out by a property that also singles out another option.'
        ],
        'drills': [
            'Name the alphabet place of five random letters, counting from EJOTY.',
            'Say the opposite of five letters without counting from A.',
            'Turn right, right, left from north in your head and name the direction.'
        ]
    },
    'os': {
        'title': 'Operating Systems Rapid Revision',
        'estimated_minutes': 5,
        'core': [
            'Kernel is the privileged core that schedules processes and manages memory/devices.',
            'Process = program in execution; thread = lightweight execution unit inside a process.',
            'CPU scheduling goals: throughput, response time, fairness, and utilization.',
            'Memory management basics: paging, virtual memory, page faults, and replacement.',
            'Concurrency primitives: mutex, semaphore, monitor; use to avoid race conditions.',
            'Deadlock conditions (Coffman): mutual exclusion, hold-and-wait, no preemption, circular wait.'
        ],
        'pitfalls': [
            'Confusing process context switch with thread switch overhead.',
            'Mixing starvation and deadlock - they are not the same failure mode.',
            'Ignoring critical-section boundaries in synchronization questions.'
        ],
        'drills': [
            'Explain FCFS vs Round Robin in 2 lines with one use-case each.',
            'Write one scenario where paging helps and one where it hurts.',
            'State one deadlock prevention strategy and trade-off.'
        ]
    },
    'ds': {
        'title': 'Data Structures Rapid Revision',
        'estimated_minutes': 5,
        'core': [
            'Pick structure by operation profile: lookup, insert, delete, traversal.',
            'Array: O(1) index access, costly middle insert/delete.',
            'Linked list: easy insert/delete with pointer, no O(1) random access.',
            'Stack (LIFO) and queue (FIFO) power many algorithmic patterns.',
            'Trees support hierarchical queries; BST/search costs depend on balance.',
            'Graphs require choosing BFS/DFS based on shortest-path and traversal needs.'
        ],
        'pitfalls': [
            'Using recursion without checking base conditions and stack depth.',
            'Assuming average-case complexity when question asks worst-case.',
            'Forgetting visited tracking in graph traversal problems.'
        ],
        'drills': [
            'Give one real-world stack and queue example each.',
            'Compare BST vs hash table for dynamic lookup workloads.',
            'List BFS and DFS time complexity in terms of V and E.'
        ]
    },
    'dbms': {
        'title': 'DBMS Rapid Revision',
        'estimated_minutes': 5,
        'core': [
            'Primary key uniquely identifies rows; foreign key enforces relationships.',
            'Normalization reduces redundancy and update anomalies.',
            'Transactions obey ACID for reliable concurrent operations.',
            'Indexes speed reads but add write overhead and storage cost.',
            'JOIN types determine row inclusion logic across tables.',
            'Isolation levels trade strict consistency for performance.'
        ],
        'pitfalls': [
            'Confusing candidate key with primary key selection.',
            'Applying too many indexes on write-heavy tables.',
            'Missing NULL behavior in joins and conditions.'
        ],
        'drills': [
            'Explain INNER JOIN vs LEFT JOIN with one mini example.',
            'State one anomaly fixed by 3NF.',
            'Give one case where denormalization is acceptable.'
        ]
    },
    'cn': {
        'title': 'Computer Networks Rapid Revision',
        'estimated_minutes': 5,
        'core': [
            'Layered design separates concerns: link, network, transport, application.',
            'IP handles addressing/routing; TCP/UDP handle end-to-end delivery behavior.',
            'TCP offers reliability, flow + congestion control; UDP favors low latency.',
            'Routing decides path between networks; switching forwards within local network.',
            'Common protocols: HTTP/HTTPS, DNS, DHCP, ARP, ICMP.',
            'Subnetting partitions address space for scalable routing and control.'
        ],
        'pitfalls': [
            'Mixing OSI conceptual layers with exact protocol placement.',
            'Confusing flow control with congestion control.',
            'Ignoring handshake/teardown sequence in TCP questions.'
        ],
        'drills': [
            'Contrast TCP and UDP in one sentence each.',
            'Trace packet flow from browser request to server response.',
            'Define subnet mask purpose in plain language.'
        ]
    }
}

# Topic-specific submodule definitions with real CS curriculum content
# Each module has: title, objective, exam_angle, start_sec, end_sec, checkpoints
SUBMODULE_DEFINITIONS = {
    # Quantitative Aptitude. Added for the real-learner pilot so that people
    # without a computer science background can take part at all - the other
    # four topics assume one.
    #
    # Every checkpoint answer here was computed before it was written down,
    # because these go in front of people who are doing a favour and a wrong
    # answer in a "correct" slot destroys their trust in everything else on
    # the page.
    #
    # All four videos are from one channel and one series, so the style does
    # not lurch between modules, and all four were verified to resolve
    # through YouTube's oembed endpoint. Re-check them with
    # scripts/check_video_links.py before any session: they are third-party
    # content and go away without warning.
    'qa': [
        {
            "title": "Percentages",
            "objective": "Convert between fractions and percentages, compute percentage change, and spot where successive changes do not cancel.",
            "exam_angle": "Placement tip: successive percentage change is the single most common trap - a rise then an equal fall never returns to the original value.",
            "video_id": "RWdNhJWwzSs",
            "start_sec": 0,
            "end_sec": 3106,
            "checkpoints": [
                {
                    "id": "qa-cp1-1",
                    "trigger_pct": 25,
                    "question": "A price rises by 20% and then falls by 20%. Compared with the original price, the final price is:",
                    "options": ["4% lower", "the same", "4% higher", "20% lower"],
                    "correct_index": 0,
                    "explanation": "100 becomes 120, then 20% of 120 is 24, giving 96. That is 4% below the original, because the fall is taken on the larger number.",
                    "hint": "Start from 100 and apply each change in turn. The fall is taken on the new price."
                },
                {
                    "id": "qa-cp1-2",
                    "trigger_pct": 55,
                    "question": "What is 15% of 240?",
                    "options": ["36", "32", "40", "24"],
                    "correct_index": 0,
                    "explanation": "10% is 24 and 5% is half of that, 12. 24 + 12 = 36.",
                    "hint": "Find 10% first, then half of that for 5%."
                },
                {
                    "id": "qa-cp1-3",
                    "trigger_pct": 85,
                    "question": "A value goes from 40 to 50. What is the percentage increase?",
                    "options": ["25%", "20%", "10%", "12.5%"],
                    "correct_index": 0,
                    "explanation": "The increase is 10, taken over the ORIGINAL 40: 10/40 = 25%. Dividing by the new value instead gives 20%, which is the usual mistake.",
                    "hint": "Divide the increase by the value it started from."
                }
            ]
        },
        {
            "title": "Ratio and Proportion",
            "objective": "Split a total in a given ratio, chain two ratios into one, and recover a quantity from a known part.",
            "exam_angle": "Placement tip: a ratio names PARTS, not amounts. 2:3 means five parts in total, which is where most errors start.",
            "video_id": "jfoJBivWlnQ",
            "start_sec": 0,
            "end_sec": 3511,
            "checkpoints": [
                {
                    "id": "qa-cp2-1",
                    "trigger_pct": 25,
                    "question": "Divide 350 in the ratio 3:4. What is the smaller share?",
                    "options": ["150", "175", "140", "120"],
                    "correct_index": 0,
                    "explanation": "3 + 4 = 7 parts, so one part is 50. The smaller share is 3 parts: 150.",
                    "hint": "Add the parts of the ratio to find what one part is worth."
                },
                {
                    "id": "qa-cp2-2",
                    "trigger_pct": 55,
                    "question": "If a:b = 2:3 and b:c = 4:5, then a:b:c is:",
                    "options": ["8:12:15", "2:3:5", "2:12:5", "8:12:20"],
                    "correct_index": 0,
                    "explanation": "Make b match: multiply the first ratio by 4 and the second by 3, giving 8:12 and 12:15, so a:b:c = 8:12:15.",
                    "hint": "Scale both ratios so that b is the same number in each."
                },
                {
                    "id": "qa-cp2-3",
                    "trigger_pct": 85,
                    "question": "Two numbers are in the ratio 5:7. If the larger is 56, the smaller is:",
                    "options": ["40", "35", "42", "48"],
                    "correct_index": 0,
                    "explanation": "7 parts = 56, so one part is 8. The smaller is 5 parts: 40.",
                    "hint": "Use the larger number to work out what one part is worth."
                }
            ]
        },
        {
            "title": "Speed, Distance and Time",
            "objective": "Apply speed = distance / time, convert units reliably, and handle average speed over equal distances.",
            "exam_angle": "Placement tip: average speed over equal distances is NOT the average of the two speeds - it is the harmonic mean, 2ab/(a+b).",
            "video_id": "jzNxXm5twx4",
            "start_sec": 0,
            "end_sec": 2502,
            "checkpoints": [
                {
                    "id": "qa-cp3-1",
                    "trigger_pct": 25,
                    "question": "72 km/h expressed in metres per second is:",
                    "options": ["20 m/s", "25 m/s", "18 m/s", "36 m/s"],
                    "correct_index": 0,
                    "explanation": "Multiply km/h by 5/18: 72 x 5/18 = 20 m/s.",
                    "hint": "Convert kilometres to metres and hours to seconds."
                },
                {
                    "id": "qa-cp3-2",
                    "trigger_pct": 55,
                    "question": "How long does a 150 km journey take at a steady 50 km/h?",
                    "options": ["3 hours", "2.5 hours", "3.5 hours", "2 hours"],
                    "correct_index": 0,
                    "explanation": "Time = distance / speed = 150 / 50 = 3 hours.",
                    "hint": "Time is distance divided by speed."
                },
                {
                    "id": "qa-cp3-3",
                    "trigger_pct": 85,
                    "question": "A car covers equal distances at 60 km/h and 40 km/h. Its average speed for the whole trip is:",
                    "options": ["48 km/h", "50 km/h", "52 km/h", "45 km/h"],
                    "correct_index": 0,
                    "explanation": "Equal distances means the harmonic mean: 2 x 60 x 40 / (60 + 40) = 48 km/h. It is below 50 because more time is spent at the slower speed.",
                    "hint": "Average speed is total distance over total time, not the average of the two speeds."
                }
            ]
        },
        {
            "title": "Time and Work",
            "objective": "Turn 'days to finish' into work per day, combine workers, and scale a job across a different number of people.",
            "exam_angle": "Placement tip: never add days. Convert each worker to a rate (1/days), add the rates, then invert.",
            "video_id": "KE7tQf9spPg",
            "start_sec": 0,
            "end_sec": 2595,
            "checkpoints": [
                {
                    "id": "qa-cp4-1",
                    "trigger_pct": 25,
                    "question": "A finishes a job in 10 days and B in 15 days. Working together they finish it in:",
                    "options": ["6 days", "12.5 days", "5 days", "25 days"],
                    "correct_index": 0,
                    "explanation": "Rates add: 1/10 + 1/15 = 1/6, so together they take 6 days. Adding or averaging the days is the common error.",
                    "hint": "Add the fraction of the job each one does in a day."
                },
                {
                    "id": "qa-cp4-2",
                    "trigger_pct": 55,
                    "question": "If 6 workers complete a job in 12 days, how long do 8 workers take at the same rate?",
                    "options": ["9 days", "16 days", "8 days", "10 days"],
                    "correct_index": 0,
                    "explanation": "Total work is 6 x 12 = 72 worker-days. Divided among 8 workers, that is 9 days.",
                    "hint": "Count the whole job in worker-days first."
                },
                {
                    "id": "qa-cp4-3",
                    "trigger_pct": 85,
                    "question": "A works twice as fast as B. Together they finish a job in 8 days. B alone would take:",
                    "options": ["24 days", "16 days", "12 days", "32 days"],
                    "correct_index": 0,
                    "explanation": "If B takes x days, A takes x/2. Their combined rate is 2/x + 1/x = 3/x = 1/8, so x = 24 days.",
                    "hint": "Write each person's daily rate in terms of B's time, then add the rates."
                }
            ]
        }
    ],
    # Logical Reasoning. One video per lesson, all from the same channel and
    # series as Quantitative Aptitude's. Where a lesson teaches two kinds of
    # question, the video covers the first and the lesson's notes
    # (utils/lesson_notes.py) cover both. The checkpoints ask about what the
    # video teaches, and each answer is recomputed in
    # tests/test_curriculum_integrity.py.
    'lr': [
        {
            "title": "Series and analogies",
            "objective": "Find the rule behind a number or letter series from its gaps, split a series that goes up and down into two, and carry a rule across an analogy.",
            "exam_angle": "Placement tip: write the gaps under the series before guessing. Most rules show up in the gaps, or in the gaps of the gaps.",
            "video_id": "gXBuL_FyahE",
            "start_sec": 0,
            "end_sec": 3613,
            "checkpoints": [
                {
                    "id": "lr-cp1-1",
                    "trigger_pct": 25,
                    "question": "Find the next term: 5, 9, 17, 33, ?",
                    "options": ["65", "49", "57", "66"],
                    "correct_index": 0,
                    "explanation": "The gaps are 4, 8, 16, each double the one before, so the next gap is 32: 33 + 32 = 65. The same rule reads as x 2 - 1.",
                    "hint": "Write the gaps between the terms and see how they grow."
                },
                {
                    "id": "lr-cp1-2",
                    "trigger_pct": 55,
                    "question": "Find the next term: 2, 9, 4, 12, 6, 15, ?",
                    "options": ["8", "18", "7", "10"],
                    "correct_index": 0,
                    "explanation": "The terms go up and down, so split them. Odd places: 2, 4, 6. Even places: 9, 12, 15. The next term is in an odd place: 8.",
                    "hint": "Read every other term."
                },
                {
                    "id": "lr-cp1-3",
                    "trigger_pct": 85,
                    "question": "Find the next letter: D, H, L, P, ?",
                    "options": ["T", "S", "U", "R"],
                    "correct_index": 0,
                    "explanation": "D = 4, H = 8, L = 12, P = 16: each is 4 places on. 16 + 4 = 20, which is T.",
                    "hint": "Turn each letter into its place in the alphabet."
                }
            ]
        },
        {
            "title": "Coding and decoding",
            "objective": "Work out how a code changes each letter, using shifts, opposite letters or alphabet places, and apply it to a new word.",
            "exam_angle": "Placement tip: write the word above its code and check the shift on every letter, not just the first.",
            "video_id": "wwN3mJ-b4FY",
            "start_sec": 0,
            "end_sec": 3530,
            "checkpoints": [
                {
                    "id": "lr-cp2-1",
                    "trigger_pct": 25,
                    "question": "In a code, PEN is written as QFO. How is INK written in that code?",
                    "options": ["JOL", "HMJ", "JOK", "KPM"],
                    "correct_index": 0,
                    "explanation": "P to Q, E to F, N to O: every letter moves one place on. I, N, K become J, O, L.",
                    "hint": "Compare each letter of PEN with the letter under it."
                },
                {
                    "id": "lr-cp2-2",
                    "trigger_pct": 55,
                    "question": "In a code, BOX is written as YLC. How is CUP written in that code?",
                    "options": ["XFK", "DVQ", "XEK", "WFK"],
                    "correct_index": 0,
                    "explanation": "B and Y, O and L, X and C each add up to 27: every letter becomes its opposite. C, U, P become X, F, K.",
                    "hint": "Add the alphabet places of each letter and its code."
                },
                {
                    "id": "lr-cp2-3",
                    "trigger_pct": 85,
                    "question": "If CAB is coded 3-1-2, how is FACE coded?",
                    "options": ["6-1-3-5", "5-1-3-6", "6-2-3-5", "7-1-3-5"],
                    "correct_index": 0,
                    "explanation": "Each letter is coded by its place in the alphabet: F = 6, A = 1, C = 3, E = 5.",
                    "hint": "A is 1, B is 2, C is 3."
                }
            ]
        },
        {
            "title": "Blood relations and directions",
            "objective": "Draw a family from a chain of relations, fix genders only from the words, and track a walk through its turns.",
            "exam_angle": "Placement tip: never take a gender from a name. If the answer depends on a gender the question does not give, look for the option that does not assume one.",
            "video_id": "LRdLhfDupMU",
            "start_sec": 0,
            "end_sec": 2538,
            "checkpoints": [
                {
                    "id": "lr-cp3-1",
                    "trigger_pct": 25,
                    "question": "Kiran's mother is Arjun's sister, and Arjun is a man. How is Arjun related to Kiran?",
                    "options": ["Uncle", "Father", "Brother", "Grandfather"],
                    "correct_index": 0,
                    "explanation": "Arjun is the brother of Kiran's mother, so he is Kiran's maternal uncle.",
                    "hint": "Start from Kiran's mother."
                },
                {
                    "id": "lr-cp3-2",
                    "trigger_pct": 55,
                    "question": "Pointing to a woman, Vikram, a man, says: 'She is the daughter of my father's only son.' How is the woman related to Vikram?",
                    "options": ["Daughter", "Sister", "Niece", "Cousin"],
                    "correct_index": 0,
                    "explanation": "Vikram is a man, so his father's only son is Vikram himself. She is his daughter.",
                    "hint": "Who is the only son of Vikram's father?"
                },
                {
                    "id": "lr-cp3-3",
                    "trigger_pct": 85,
                    "question": "P is Q's brother. R is P's father. S is R's mother. How is Q related to S?",
                    "options": ["Grandchild", "Grandson", "Child", "Niece"],
                    "correct_index": 0,
                    "explanation": "R is the father of P and Q, and S is R's mother, so Q is S's grandchild. Nothing says whether Q is male or female, so Grandson cannot be told.",
                    "hint": "Two generations separate Q from S. Is Q's gender given?"
                }
            ]
        },
        {
            "title": "Seating and ranking arrangements",
            "objective": "Place people in a row or round a table from their clues, read left and right from the seated person's view, and count ranks from both ends.",
            "exam_angle": "Placement tip: draw the seats first and place the clue that fixes someone exactly. When a clue allows two places, keep both until another clue rules one out.",
            "video_id": "GYe98jwCn7g",
            "start_sec": 0,
            "end_sec": 3486,
            "checkpoints": [
                {
                    "id": "lr-cp4-1",
                    "trigger_pct": 25,
                    "question": "A, B, C and D sit in a row facing north. A is at the left end. C sits immediately to the right of A. D is not at the right end. Who is at the right end?",
                    "options": ["B", "D", "C", "A"],
                    "correct_index": 0,
                    "explanation": "Number the seats 1 to 4 from the left. A is 1 and C is 2. D is not 4, so D is 3 and B is at the right end.",
                    "hint": "Facing north, a person's right is your right as you look at the drawing."
                },
                {
                    "id": "lr-cp4-2",
                    "trigger_pct": 55,
                    "question": "Five people sit round a circular table facing the centre. Going clockwise they are A, B, C, D and E. Who sits immediately to the right of C?",
                    "options": ["B", "D", "A", "E"],
                    "correct_index": 0,
                    "explanation": "Facing the centre, a person's right is anticlockwise on the drawing. Anticlockwise from C is B.",
                    "hint": "Imagine sitting in C's seat, facing the middle."
                },
                {
                    "id": "lr-cp4-3",
                    "trigger_pct": 85,
                    "question": "A, B, C and D sit in a row facing north. B sits second to the right of A. C is not next to B. Who is at the left end?",
                    "options": ["C", "A", "D", "B"],
                    "correct_index": 0,
                    "explanation": "B is two seats right of A, so A and B are in seats 1 and 3, or 2 and 4. In the first case C must take seat 2 or 4, both next to B, so it fails. So A is 2, B is 4, C is 1 and D is 3: C is at the left end.",
                    "hint": "Try both places for A and B."
                }
            ]
        }
    ],
    'os': [
        {
            "title": "Process & Thread Lifecycle",
            "objective": "Understand how processes are created, scheduled, and terminated - and how threads differ from processes.",
            "exam_angle": "GATE tip: Process state diagrams and context switch overhead appear in almost every OS paper.",
            # Replaced 26QPDBe-NB8, which is a history of operating systems
            # (Multics, Unix, MS-DOS) and contains no process or thread content.
            "video_id": "hpfeXwS8s78",
            "start_sec": 0,
            "end_sec": 2243,
            "checkpoints": [
                {
                    "id": "os-cp1-1", "trigger_pct": 30,
                    "question": "A process moves from Running to Waiting state. What is the most likely cause?",
                    "options": ["It requested an I/O operation", "It was preempted by the scheduler", "It completed execution", "A higher-priority process arrived"],
                    "correct_index": 0,
                    "explanation": "Running → Waiting happens on I/O requests. Preemption causes Running → Ready."
                },
                {
                    "id": "os-cp1-2", "trigger_pct": 65,
                    "question": "Why is thread context switching cheaper than process context switching?",
                    "options": ["Threads share the same address space and page tables", "Threads have their own memory space", "Threads don't use the CPU", "Threads skip OS scheduling"],
                    "correct_index": 0,
                    "explanation": "Threads within the same process share memory mappings, so the OS doesn't need to reload page tables."
                },
                {
                    "id": "os-cp1-3", "trigger_pct": 85,
                    "question": "Which scheduling algorithm can cause starvation of low-priority processes?",
                    "options": ["Priority Scheduling", "Round Robin", "FCFS", "Shortest Job First (non-preemptive)"],
                    "correct_index": 0,
                    "explanation": "Priority Scheduling starves low-priority processes if high-priority ones keep arriving."
                }
            ]
        },
        {
            "title": "Virtual Memory & Page Replacement",
            "objective": "Master paging, virtual address translation, page faults, and replacement policies like LRU and FIFO.",
            "exam_angle": "GATE tip: Numerical questions on page fault counts with reference strings are extremely common.",
            # Ran to 8:00, which stopped before "FIFO page replacement" at
            # 10:41 - the replacement half of this submodule's own title.
            "video_id": "FWoMSiMep80",
            "start_sec": 0,
            "end_sec": 1208,
            "checkpoints": [
                {
                    "id": "os-cp2-1", "trigger_pct": 30,
                    "question": "In demand paging, when does a page fault occur?",
                    "options": ["A referenced page is not in physical memory", "The page table is full", "The CPU runs out of registers", "The disk is too slow"],
                    "correct_index": 0,
                    "explanation": "A page fault is triggered when the MMU can't find the referenced page in the TLB or page table (page not in RAM)."
                },
                {
                    "id": "os-cp2-2", "trigger_pct": 65,
                    "question": "Belady's anomaly means that adding more frames can increase page faults. Which algorithm suffers from this?",
                    "options": ["FIFO", "LRU", "Optimal", "Clock"],
                    "correct_index": 0,
                    "explanation": "FIFO exhibits Belady's anomaly. LRU and Optimal do not."
                },
                {
                    "id": "os-cp2-3", "trigger_pct": 85,
                    "question": "Thrashing occurs when a process spends more time page faulting than executing. What is the primary cause?",
                    "options": ["Too many processes competing for too few frames", "Too many CPU cores", "Page table is stored in ROM", "No virtual memory is enabled"],
                    "correct_index": 0,
                    "explanation": "Thrashing is caused by insufficient physical memory frames relative to working set size."
                }
            ]
        },
        {
            "title": "Process Synchronisation & Semaphores",
            "objective": "Understand race conditions, the critical-section problem, and how semaphores and monitors enforce mutual exclusion.",
            "exam_angle": "GATE tip: Questions often ask whether a given semaphore usage actually guarantees mutual exclusion and progress.",
            # Ran to 8:00, cutting off mid-way through the producer-consumer
            # derivation and before semaphores are introduced at all.
            "video_id": "ph2awKa8r5Y",
            "start_sec": 0,
            "end_sec": 1285,
            "checkpoints": [
                {
                    "id": "os-cp3-1", "trigger_pct": 30,
                    "question": "Which requirement of the critical-section problem guarantees that a process wanting to enter its critical section is not postponed indefinitely?",
                    "options": ["Bounded waiting", "Mutual exclusion", "Progress", "Preemption"],
                    "correct_index": 0,
                    "explanation": "Bounded waiting caps how many times other processes may enter first, so no process waits forever."
                },
                {
                    "id": "os-cp3-2", "trigger_pct": 65,
                    "question": "A semaphore initialized to 1 and used for mutual exclusion is called a:",
                    "options": ["Binary semaphore (mutex)", "Counting semaphore", "Spinlock", "Monitor"],
                    "correct_index": 0,
                    "explanation": "A binary semaphore with value 0 or 1 used for mutual exclusion is functionally a mutex."
                },
                {
                    "id": "os-cp3-3", "trigger_pct": 85,
                    "question": "What distinguishes a monitor from a semaphore?",
                    "options": ["Monitor enforces mutual exclusion automatically; semaphore requires explicit lock/unlock", "Semaphore is faster than a monitor", "Monitor can only be used in user space", "Semaphore prevents all deadlocks automatically"],
                    "correct_index": 0,
                    "explanation": "Monitors encapsulate shared data and enforce mutual exclusion by design, reducing programmer error vs raw semaphores."
                }
            ]
        },
        {
            "title": "Disk Scheduling Algorithms",
            "objective": "Work through FCFS, SSTF, SCAN and LOOK, and compute total head movement for a given request queue.",
            "exam_angle": "GATE tip: Disk scheduling questions usually require calculating total head movement in cylinder steps.",
            # Replaced Ak1a0MnvTH0, a 118-minute video with no chapters that
            # was served in full. Retitled to match what is actually taught:
            # file allocation methods are not covered here.
            #
            # Note on picking replacements: uEM7LfP_0mw was the first choice
            # and resolves fine on the watch page, but returns HTTP 401 from
            # oembed because embedding is disabled - so it would have rendered
            # as an unplayable frame. Candidates must be checked for
            # embeddability, not just existence.
            "video_id": "rVvL6v50qr0",
            "start_sec": 0,
            "end_sec": 1175,
            "checkpoints": [
                {
                    "id": "os-cp4-1", "trigger_pct": 30,
                    "question": "Which file allocation method suffers from external fragmentation and restricts files from expanding dynamically?",
                    "options": ["Contiguous Allocation", "Linked Allocation", "Indexed Allocation", "Inverted Allocation"],
                    "correct_index": 0,
                    "explanation": "Contiguous allocation requires continuous blocks, leading to external fragmentation and sizing limits."
                },
                {
                    "id": "os-cp4-2", "trigger_pct": 65,
                    "question": "What is the key advantage of Indexed Allocation over Linked Allocation for file blocks?",
                    "options": ["Direct/random access support without sequential pointer traversal", "No disk space overhead for index pointers", "Simple single-pointer header", "Elimination of file system crashes"],
                    "correct_index": 0,
                    "explanation": "Indexed allocation groups all block pointers into an index block, permitting O(1) random access to any block."
                },
                {
                    "id": "os-cp4-3", "trigger_pct": 85,
                    "question": "In disk scheduling, how does the LOOK algorithm differ from the SCAN (elevator) algorithm?",
                    "options": ["LOOK reverses direction immediately if no more requests exist in the current direction, without reaching the disk edge", "LOOK only moves in one direction and never reverses", "LOOK is a non-preemptive CPU scheduler", "LOOK guarantees zero variance in response times"],
                    "correct_index": 0,
                    "explanation": "LOOK only travels as far as the furthest request in each direction and reverses, avoiding unnecessary sweeps to the disk ends."
                }
            ]
        }
    ],
    'ds': [
        {
            "title": "Complexity Analysis & Linear Structures",
            "objective": "Master abstract data types, Big-O reasoning, and the cost model behind static arrays, dynamic arrays and linked lists.",
            "exam_angle": "GATE tip: Time complexity questions often compare array vs linked list for insert/delete at arbitrary positions.",
            # 0:00-58:26 of the full course: abstract data types, Big-O,
            # static and dynamic arrays, singly and doubly linked lists.
            "video_id": "RBSGKlAvoiM",
            "start_sec": 0,
            "end_sec": 3506,
            "checkpoints": [
                {
                    "id": "ds-cp1-1", "trigger_pct": 30,
                    "question": "What is the time complexity of inserting an element at the beginning of a singly linked list?",
                    "options": ["O(1)", "O(n)", "O(log n)", "O(n²)"],
                    "correct_index": 0,
                    "explanation": "Inserting at the head of a linked list only requires updating the head pointer: O(1)."
                },
                {
                    "id": "ds-cp1-2", "trigger_pct": 65,
                    "question": "Accessing the element at index i is O(1) for an array but O(n) for a linked list. Why?",
                    "options": ["An array's elements are contiguous, so the address is computed arithmetically", "Arrays are always sorted and linked lists are not", "Linked lists store elements on disk", "Arrays cache every index in a lookup table"],
                    "correct_index": 0,
                    "explanation": "An array's address is base + i × element_size, computed in constant time. A linked list must follow i pointers."
                },
                {
                    "id": "ds-cp1-3", "trigger_pct": 85,
                    "question": "A dynamic array doubles its capacity when full. What is the amortised cost of a single append?",
                    "options": ["O(1)", "O(n)", "O(log n)", "O(n log n)"],
                    "correct_index": 0,
                    "explanation": "Doubling makes copies rare: n appends cost O(n) in total, so each append is O(1) amortised even though one of them is O(n)."
                }
            ]
        },
        {
            "title": "Stacks & Queues",
            "objective": "Understand stack and queue semantics, their array and linked-list implementations, and where each is the right choice.",
            "exam_angle": "GATE tip: Questions often ask which structure models a given access pattern, or to simulate a sequence of push/pop operations.",
            # 58:26-91:32: stack introduction, implementation and code, then
            # queue introduction, implementation and code.
            "video_id": "RBSGKlAvoiM",
            "start_sec": 3506,
            "end_sec": 5492,
            "checkpoints": [
                {
                    "id": "ds-cp2-1", "trigger_pct": 30,
                    "question": "Which data structure is most suitable for implementing function call recursion in programming languages?",
                    "options": ["Stack", "Queue", "Heap", "Hash table"],
                    "correct_index": 0,
                    "explanation": "Call frames are pushed on entry and popped on return, which is exactly last-in-first-out behaviour."
                },
                {
                    "id": "ds-cp2-2", "trigger_pct": 65,
                    "question": "A deque (double-ended queue) generalises both stack and queue. Which operation is NOT O(1) for a deque?",
                    "options": ["Access by arbitrary index", "Insert at front", "Insert at back", "Remove from front"],
                    "correct_index": 0,
                    "explanation": "A deque gives O(1) insert and remove at both ends, but indexing into the middle is not a deque operation."
                },
                {
                    "id": "ds-cp2-3", "trigger_pct": 85,
                    "question": "You implement a queue using two stacks. What is the amortised cost of a dequeue?",
                    "options": ["O(1)", "O(n)", "O(log n)", "O(n²)"],
                    "correct_index": 0,
                    "explanation": "Each element is moved between the two stacks at most once, so the cost spread over a sequence of operations is constant."
                }
            ]
        },
        {
            "title": "Binary Search Trees & Traversals",
            "objective": "Master BST insertion, removal and the four traversal orders, and understand why an unbalanced BST degrades to a list.",
            "exam_angle": "GATE tip: BST worst-case height (skewed tree = O(n)) vs a balanced tree's O(log n) is a classic exam contrast.",
            # 183:54-239:26: BST introduction, insertion, removal, traversals
            # and code. The previous video (qH6yxkw0u78) was a 15-minute
            # introduction to trees that contained no BST content at all,
            # despite the submodule being titled for it.
            "video_id": "RBSGKlAvoiM",
            "start_sec": 11034,
            "end_sec": 14366,
            "checkpoints": [
                {
                    "id": "ds-cp3-1", "trigger_pct": 30,
                    "question": "What is the worst-case time complexity of search in an unbalanced Binary Search Tree?",
                    "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
                    "correct_index": 0,
                    "explanation": "A skewed BST degenerates to a linked list: search becomes O(n) in the worst case."
                },
                {
                    "id": "ds-cp3-2", "trigger_pct": 65,
                    "question": "Which traversal of a BST visits nodes in sorted (ascending) order?",
                    "options": ["In-order", "Pre-order", "Post-order", "Level-order"],
                    "correct_index": 0,
                    "explanation": "In-order traversal visits left subtree, node, then right subtree, which yields ascending order for a BST."
                },
                {
                    "id": "ds-cp3-3", "trigger_pct": 85,
                    "question": "When deleting a BST node that has two children, which node replaces it?",
                    "options": ["Its in-order successor or predecessor", "Its parent", "The deepest leaf in the tree", "The root of the tree"],
                    "correct_index": 0,
                    "explanation": "Replacing with the in-order successor (smallest in the right subtree) or predecessor preserves the BST ordering property."
                }
            ]
        },
        {
            "title": "Hashing & Hash Tables",
            "objective": "Understand hash functions, separate chaining, open addressing and linear probing, and how load factor drives performance.",
            "exam_angle": "GATE tip: Collision-resolution questions ask you to simulate probing sequences and count comparisons.",
            # 239:26-286:36: hash functions, separate chaining and its code,
            # open addressing, linear probing.
            "video_id": "RBSGKlAvoiM",
            "start_sec": 14366,
            "end_sec": 17196,
            "checkpoints": [
                {
                    "id": "ds-cp4-1", "trigger_pct": 30,
                    "question": "In open addressing (linear probing), what happens when the hash table becomes very full?",
                    "options": ["Clustering increases, making search degrade toward O(n)", "Performance improves due to cache locality", "Collisions become impossible", "The table automatically resizes"],
                    "correct_index": 0,
                    "explanation": "Primary clustering makes probe sequences longer as the load factor rises, so lookups degrade toward linear scanning."
                },
                {
                    "id": "ds-cp4-2", "trigger_pct": 65,
                    "question": "With separate chaining, what is the worst-case time complexity of a lookup?",
                    "options": ["O(n)", "O(1)", "O(log n)", "O(n log n)"],
                    "correct_index": 0,
                    "explanation": "If every key hashes to the same bucket, the chain holds all n entries and lookup becomes a linear scan."
                },
                {
                    "id": "ds-cp4-3", "trigger_pct": 85,
                    "question": "A hash table's load factor is defined as which ratio?",
                    "options": ["Number of stored entries divided by number of buckets", "Number of buckets divided by number of entries", "Number of collisions divided by number of lookups", "Table size in bytes divided by key size"],
                    "correct_index": 0,
                    "explanation": "Load factor α = n/m. It is the parameter that governs expected probe length, which is why implementations resize once it crosses a threshold."
                }
            ]
        },
        {
            "title": "Heaps & Priority Queues",
            "objective": "Master the heap property, heapify, heap sort, and how an array represents a complete binary tree.",
            "exam_angle": "GATE tip: Build-Heap being O(n) rather than O(n log n) is a frequently tested subtlety.",
            # The full 51-minute lecture: binary tree representation, complete
            # trees, insert, delete, heap sort, heapify, priority queues.
            "video_id": "HqPJF2L5h9U",
            "start_sec": 0,
            "end_sec": 3068,
            "checkpoints": [
                {
                    "id": "ds-cp5-1", "trigger_pct": 30,
                    "question": "In a max-heap, which property must hold for every node?",
                    "options": ["A node's value ≥ both its children's values", "A node's value ≤ both its children's values", "Left child > right child always", "All leaf nodes have equal values"],
                    "correct_index": 0,
                    "explanation": "The max-heap property requires every parent to be at least as large as its children, which puts the maximum at the root."
                },
                {
                    "id": "ds-cp5-2", "trigger_pct": 65,
                    "question": "What is the worst-case time complexity of building a binary heap of size n using the bottom-up heapify (Build-Heap) algorithm?",
                    "options": ["O(n)", "O(n log n)", "O(log n)", "O(n²)"],
                    "correct_index": 0,
                    "explanation": "Most nodes are near the bottom and sift down only a short distance; summing the work over all levels gives O(n), not O(n log n)."
                },
                {
                    "id": "ds-cp5-3", "trigger_pct": 85,
                    "question": "A heap is stored in an array with the root at index 0. Where are the children of the node at index i?",
                    "options": ["2i+1 and 2i+2", "i+1 and i+2", "i/2 and i/2+1", "2i and 2i+1"],
                    "correct_index": 0,
                    "explanation": "Because a heap is a complete binary tree, the layout is implicit: children of i sit at 2i+1 and 2i+2, and the parent at (i-1)/2."
                }
            ]
        },
        {
            "title": "Graphs: Representation & Traversal",
            "objective": "Understand adjacency lists and matrices, depth-first and breadth-first traversal, and how to answer reachability questions on a graph.",
            "exam_angle": "GATE tip: Questions ask which traversal to use, and compare adjacency list vs matrix space for sparse and dense graphs.",
            # 2:23-60:44: graph basics, depth-first and breadth-first traversal,
            # has-path, undirected path, connected components.
            "video_id": "tWVWeAqZ0WU",
            "start_sec": 143,
            "end_sec": 3644,
            "checkpoints": [
                {
                    "id": "ds-cp6-1", "trigger_pct": 30,
                    "question": "For a sparse graph with V vertices and E edges, why is an adjacency list preferred over an adjacency matrix?",
                    "options": ["It uses O(V+E) space instead of O(V²)", "It allows O(1) edge-existence checks", "It keeps the vertices sorted", "It supports negative edge weights"],
                    "correct_index": 0,
                    "explanation": "A matrix always costs O(V²) regardless of how few edges exist. A list stores only the edges present, so sparse graphs use far less memory."
                },
                {
                    "id": "ds-cp6-2", "trigger_pct": 65,
                    "question": "To find the shortest path between two nodes in an UNWEIGHTED graph, which traversal should you use?",
                    "options": ["Breadth-first search", "Depth-first search", "Either gives the shortest path", "Neither; only Dijkstra works"],
                    "correct_index": 0,
                    "explanation": "BFS explores by increasing distance, so the first time it reaches a node it has used the fewest possible edges. DFS offers no such guarantee."
                },
                {
                    "id": "ds-cp6-3", "trigger_pct": 85,
                    "question": "Which data structure does an iterative depth-first search use to track nodes still to visit?",
                    "options": ["Stack", "Queue", "Priority queue", "Hash set"],
                    "correct_index": 0,
                    "explanation": "DFS explores the most recently discovered node first, which is stack behaviour. Swapping the stack for a queue turns the same algorithm into BFS."
                }
            ]
        },
        {
            "title": "Union-Find & Minimum Spanning Trees",
            "objective": "Understand the union-find (disjoint set) structure with path compression, and how Kruskal's algorithm uses it to build a minimum spanning tree.",
            "exam_angle": "GATE tip: Kruskal vs Prim trade-offs, and the near-constant amortised cost of union-find with path compression, are both commonly examined.",
            # 148:26-183:54 of the full course: union-find introduction,
            # Kruskal's algorithm, union and find operations, path compression
            # and code. Minimum spanning trees are core GATE material.
            "video_id": "RBSGKlAvoiM",
            "start_sec": 8906,
            "end_sec": 11034,
            "checkpoints": [
                {
                    "id": "ds-cp7-1", "trigger_pct": 30,
                    "question": "Kruskal's algorithm sorts edges by weight and adds each one unless it would form a cycle. Which structure detects the cycle efficiently?",
                    "options": ["Union-find (disjoint set)", "A min-heap", "A hash table of visited nodes", "An adjacency matrix"],
                    "correct_index": 0,
                    "explanation": "Two endpoints already in the same set means adding the edge closes a cycle. Union-find answers that in near-constant amortised time."
                },
                {
                    "id": "ds-cp7-2", "trigger_pct": 65,
                    "question": "What does path compression do in a union-find structure?",
                    "options": ["Points every node visited during a find directly at the root", "Sorts the elements within each set", "Merges all sets into one", "Rebalances the tree to equal depth on both sides"],
                    "correct_index": 0,
                    "explanation": "Flattening the path during a find makes later finds on those nodes O(1) in practice; with union by rank the amortised cost is the inverse Ackermann function."
                },
                {
                    "id": "ds-cp7-3", "trigger_pct": 85,
                    "question": "For a dense graph, which minimum spanning tree algorithm is generally preferred?",
                    "options": ["Prim's, because its cost depends on vertices rather than sorting all edges", "Kruskal's, because sorting is always cheaper", "Either; they have identical complexity", "Neither works on dense graphs"],
                    "correct_index": 0,
                    "explanation": "Kruskal sorts E edges at O(E log E), which hurts when E approaches V². Prim with an adjacency matrix runs in O(V²), which is better for dense graphs."
                }
            ]
        },
        {
            "title": "Shortest Paths: Dijkstra's Algorithm",
            "objective": "Work through Dijkstra's single-source shortest path algorithm step by step, and understand the assumption that makes it fail on negative edges.",
            "exam_angle": "GATE tip: Questions ask you to trace the algorithm's distance array step by step, and to explain why negative weights break it.",
            # Added for the same reason as the submodule above: single-source
            # shortest paths are core GATE material that no video covered. The
            # graph traversal submodule teaches BFS and DFS only.
            "video_id": "GGBLtcM26xA",
            "start_sec": 0,
            "end_sec": 1190,
            "checkpoints": [
                {
                    "id": "ds-cp8-1", "trigger_pct": 30,
                    "question": "Why can't Dijkstra's algorithm handle graphs with negative edge weights?",
                    "options": ["It assumes all relaxations are final once a node is settled", "It uses BFS, which doesn't support weights", "It only works on trees", "It requires the graph to be directed"],
                    "correct_index": 0,
                    "explanation": "Dijkstra marks a node 'settled' when it is popped. A negative edge could later make that node reachable more cheaply, violating the assumption."
                },
                {
                    "id": "ds-cp8-2", "trigger_pct": 65,
                    "question": "Using a binary min-heap, what is the time complexity of Dijkstra's algorithm on a graph with V vertices and E edges?",
                    "options": ["O((V + E) log V)", "O(V²)", "O(E log E)", "O(V + E)"],
                    "correct_index": 0,
                    "explanation": "Each vertex is extracted once at O(log V) and each edge may trigger one decrease-key, also O(log V), giving O((V+E) log V)."
                },
                {
                    "id": "ds-cp8-3", "trigger_pct": 85,
                    "question": "Which algorithm correctly handles negative edge weights and detects negative cycles?",
                    "options": ["Bellman-Ford", "Dijkstra's", "Prim's", "Breadth-first search"],
                    "correct_index": 0,
                    "explanation": "Bellman-Ford relaxes every edge V-1 times. A further successful relaxation on the Vth pass proves a negative cycle exists."
                }
            ]
        }
    ],
    'dbms': [
        {
            "title": "Relational Model, Keys & SQL Fundamentals",
            "objective": "Understand relational algebra, key types, SQL joins, and aggregate functions with GROUP BY and HAVING.",
            "exam_angle": "GATE tip: Relational algebra expressions and SQL query output prediction are near-guaranteed exam questions.",
            # Ran 0:00-7:00 of a 260-minute course, which is its introduction.
            # "Tables & Keys" begins at 23:10 and "SQL Basics" at 43:31, so
            # neither subject named in this submodule's title was reached.
            # Ends before the MySQL installation chapters at 52:26.
            "video_id": "HXV3zeQKqGY",
            "start_sec": 156,
            "end_sec": 3146,
            "checkpoints": [
                {
                    "id": "db-cp1-1", "trigger_pct": 30,
                    "question": "What distinguishes a candidate key from a primary key?",
                    "options": ["A relation can have multiple candidate keys; only one is chosen as primary key", "Candidate keys allow NULL values", "Primary keys are not unique", "Candidate keys can have duplicate values"],
                    "correct_index": 0,
                    "explanation": "All candidate keys are unique and minimal. The DBA picks one to be the primary key; the rest are alternate keys."
                },
                {
                    "id": "db-cp1-2", "trigger_pct": 65,
                    "question": "A LEFT OUTER JOIN between tables A and B returns:",
                    "options": ["All rows from A, with NULLs for non-matching rows in B", "Only matching rows from both tables", "All rows from both A and B", "All rows from B, with NULLs for non-matching rows in A"],
                    "correct_index": 0,
                    "explanation": "LEFT JOIN keeps all rows from the left table and fills unmatched right-side columns with NULL."
                },
                {
                    "id": "db-cp1-3", "trigger_pct": 85,
                    "question": "What is the difference between WHERE and HAVING in SQL?",
                    "options": ["WHERE filters rows before grouping; HAVING filters groups after aggregation", "HAVING filters rows before grouping; WHERE filters after", "Both are identical in function", "WHERE works only with JOINs"],
                    "correct_index": 0,
                    "explanation": "WHERE operates on individual rows before GROUP BY. HAVING filters the resulting groups after aggregation."
                }
            ]
        },
        {
            "title": "Normalisation & Database Design",
            "objective": "Apply functional dependencies, identify anomalies, and normalise relations to 1NF, 2NF, 3NF, and BCNF.",
            "exam_angle": "GATE tip: Given a relation and FDs, finding the highest normal form it satisfies is a classic 2-mark question.",
            # Ran to 8:00, which ends inside 2NF. 3NF, 4NF and 5NF were never
            # shown despite being the substance of the submodule.
            "video_id": "GFQaEYEc8_8",
            "start_sec": 0,
            "end_sec": 1714,
            "checkpoints": [
                {
                    "id": "db-cp2-1", "trigger_pct": 30,
                    "question": "A relation is in 2NF if it is in 1NF and:",
                    "options": ["No non-prime attribute is partially dependent on any candidate key", "No transitive dependencies exist", "All attributes are multivalued", "The primary key has only one attribute"],
                    "correct_index": 0,
                    "explanation": "2NF eliminates partial dependencies: every non-prime attribute must depend on the whole key, not part of it."
                },
                {
                    "id": "db-cp2-2", "trigger_pct": 65,
                    "question": "Which anomaly occurs when updating one tuple's data requires updating multiple tuples to maintain consistency?",
                    "options": ["Update anomaly", "Insertion anomaly", "Deletion anomaly", "Key anomaly"],
                    "correct_index": 0,
                    "explanation": "Update anomalies arise from redundancy: the same fact stored in multiple rows must be updated everywhere consistently."
                },
                {
                    "id": "db-cp2-3", "trigger_pct": 85,
                    "question": "BCNF is stricter than 3NF. Which condition makes a relation in 3NF but NOT in BCNF?",
                    "options": ["A non-trivial FD X→Y where X is not a superkey, but Y is a prime attribute", "A transitive dependency on a non-prime attribute", "Two candidate keys with identical attributes", "A multivalued dependency exists"],
                    "correct_index": 0,
                    "explanation": "3NF allows FDs where the determinant isn't a superkey if the dependent is a prime attribute. BCNF prohibits this."
                }
            ]
        },
        {
            "title": "Transactions, Concurrency & Recovery",
            "objective": "Master ACID properties, isolation levels, concurrency control protocols, and crash recovery mechanisms.",
            "exam_angle": "GATE tip: Serializability of schedules (conflict vs view) and lock-based protocol questions are very common.",
            # Ran to 8:00, ending just after "Atomicity and aborts". Isolation
            # levels (9:44) and serializability (21:53) were never reached.
            "video_id": "5ZjhNTM8XU8",
            "start_sec": 0,
            "end_sec": 2468,
            "checkpoints": [
                {
                    "id": "db-cp3-1", "trigger_pct": 30,
                    "question": "Which ACID property ensures that once a transaction commits, its changes survive system crashes?",
                    "options": ["Durability", "Atomicity", "Consistency", "Isolation"],
                    "correct_index": 0,
                    "explanation": "Durability guarantees committed data is permanently saved, typically via write-ahead logging (WAL)."
                },
                {
                    "id": "db-cp3-2", "trigger_pct": 65,
                    "question": "Two transactions are in conflict if they access the same data item and:",
                    "options": ["At least one of them is a write operation", "Both are read operations", "They run on different CPUs", "They access different tables"],
                    "correct_index": 0,
                    "explanation": "Read-Read is non-conflicting. Read-Write and Write-Write on the same item are conflicts."
                },
                {
                    "id": "db-cp3-3", "trigger_pct": 85,
                    "question": "The 'dirty read' problem occurs at which isolation level?",
                    "options": ["Read Uncommitted", "Read Committed", "Repeatable Read", "Serializable"],
                    "correct_index": 0,
                    "explanation": "Read Uncommitted allows reading uncommitted (dirty) data from other transactions - the lowest isolation level."
                }
            ]
        },
        {
            "title": "Indexing with B-Trees and B+ Trees",
            "objective": "Master multi-level indexing, m-way search trees, and B-tree and B+ tree structure, insertion and node capacity.",
            "exam_angle": "GATE tip: Understanding the minimum and maximum node capacity of a B+ Tree of order 'p' is a core GATE calculation.",
            # The title names index structures only: this video does not cover
            # algebraic query plan optimisation.
            "video_id": "aZjYr87r1b8",
            "start_sec": 0,
            "end_sec": 2381,
            "checkpoints": [
                {
                    "id": "db-cp4-1", "trigger_pct": 30,
                    "question": "In a B+ Tree index, where are the actual data pointers (or database rows) stored?",
                    "options": ["Only in the leaf nodes", "In both internal and leaf nodes", "Only in the root node", "In a separate hash bucket"],
                    "correct_index": 0,
                    "explanation": "B+ Trees store all keys and data pointers in the leaf nodes, while internal nodes contain only routing keys."
                },
                {
                    "id": "db-cp4-2", "trigger_pct": 65,
                    "question": "What is the difference between a dense index and a sparse index?",
                    "options": ["Dense index has an entry for every search key value in the relation; sparse index has entries for only some values", "Sparse index has more keys than a dense index", "Dense index only works for primary keys", "Sparse index is always stored in main memory"],
                    "correct_index": 0,
                    "explanation": "A dense index indexes every record, whereas a sparse index indexes blocks or only subset records to save index space."
                },
                {
                    "id": "db-cp4-3", "trigger_pct": 85,
                    "question": "Which relational algebra optimization rule is most critical for reducing intermediate relation sizes early in execution?",
                    "options": ["Pushing selections (σ) down past joins", "Pushing projections (π) up past selections", "Combining selections into Cartesian products", "Converting left joins to outer joins"],
                    "correct_index": 0,
                    "explanation": "Pushing selections (σ) down reduces the number of rows processed by subsequent costly operations like joins (⨝)."
                }
            ]
        }
    ],
    'cn': [
        {
            "title": "Network Architecture & Addressing",
            "objective": "Understand OSI vs TCP/IP layering, IP addressing, subnetting, and ARP/ICMP roles.",
            "exam_angle": "GATE tip: Subnetting calculations (hosts per subnet, network address, broadcast) are standard numerical questions.",
            # Ran to 7:00, which stopped before "Packet switching and IP" at
            # 9:11 - the addressing half of this submodule's own title.
            "video_id": "3QhU9jd03a0",
            "start_sec": 0,
            "end_sec": 739,
            "checkpoints": [
                {
                    "id": "cn-cp1-1", "trigger_pct": 30,
                    "question": "In the OSI model, which layer is responsible for logical addressing and routing between networks?",
                    "options": ["Network Layer (Layer 3)", "Data Link Layer (Layer 2)", "Transport Layer (Layer 4)", "Session Layer (Layer 5)"],
                    "correct_index": 0,
                    "explanation": "The Network Layer handles IP addressing and routing (forwarding packets across networks)."
                },
                {
                    "id": "cn-cp1-2", "trigger_pct": 65,
                    "question": "A subnet mask of /26 means how many host addresses are available per subnet?",
                    "options": ["62", "64", "126", "30"],
                    "correct_index": 0,
                    "explanation": "/26 leaves 6 host bits: 2⁶ = 64 total, minus network and broadcast = 62 usable hosts."
                },
                {
                    "id": "cn-cp1-3", "trigger_pct": 85,
                    "question": "ARP (Address Resolution Protocol) maps which two types of addresses?",
                    "options": ["IP address to MAC address", "MAC address to DNS name", "Port number to IP address", "IP address to domain name"],
                    "correct_index": 0,
                    "explanation": "ARP resolves an IP address to the corresponding MAC (hardware) address on a local network."
                }
            ]
        },
        {
            "title": "Transport Layer: TCP and UDP",
            "objective": "Understand what the transport layer is responsible for, how TCP provides reliable ordered delivery, and when UDP is the better choice.",
            "exam_angle": "GATE tip: TCP sequence number and acknowledgement number calculations appear in numerical questions.",
            # Replaced Hyx1RaIVOxU, a 117-minute video with no chapters that was
            # served as its first 8 minutes.
            "video_id": "kAty4mKczEg",
            "start_sec": 0,
            "end_sec": 971,
            "checkpoints": [
                {
                    "id": "cn-cp2-1", "trigger_pct": 30,
                    "question": "In TCP's 3-way handshake, what does the server send in the second step?",
                    "options": ["SYN-ACK", "SYN", "ACK", "FIN-ACK"],
                    "correct_index": 0,
                    "explanation": "Client sends SYN → Server replies SYN-ACK → Client sends ACK. This establishes the TCP connection."
                },
                {
                    "id": "cn-cp2-2", "trigger_pct": 65,
                    "question": "What is the purpose of TCP's sliding window mechanism?",
                    "options": ["Flow control - limits sender rate to receiver's buffer capacity", "Congestion control - detects network overload", "Error detection - checksums incoming packets", "Routing - selects the best network path"],
                    "correct_index": 0,
                    "explanation": "The sliding window controls how many bytes can be sent before requiring an ACK, matching sender rate to receiver capacity."
                },
                {
                    "id": "cn-cp2-3", "trigger_pct": 85,
                    "question": "Which application is best suited for UDP over TCP?",
                    "options": ["Live video streaming where some packet loss is acceptable", "Online banking transactions", "Email delivery", "File download with integrity guarantee"],
                    "correct_index": 0,
                    "explanation": "UDP's low latency is preferred for real-time media. Banking/files need TCP's reliability guarantees."
                }
            ]
        },
        {
            "title": "Application Layer Protocols",
            "objective": "Understand HTTP, FTP, SMTP and POP: what each protocol is for, which transport it runs over, and the port numbers they use.",
            "exam_angle": "GATE tip: Protocol-to-port-number mappings and which protocols use TCP versus UDP are frequently examined.",
            # Retitled: web security is not covered in this lecture. It is
            # taught in the cryptography submodule that follows.
            "video_id": "pnoWCK82apU",
            "start_sec": 0,
            "end_sec": 1065,
            "checkpoints": [
                {
                    "id": "cn-cp3-1", "trigger_pct": 30,
                    "question": "In DNS resolution, which server is queried first when a browser needs to resolve a domain name?",
                    "options": ["The local resolver / ISP's recursive resolver", "The root name server directly", "The authoritative name server", "The TLD name server"],
                    "correct_index": 0,
                    "explanation": "The OS first queries the local DNS resolver (often the ISP). It then does recursive lookup through root → TLD → authoritative."
                },
                {
                    "id": "cn-cp3-2", "trigger_pct": 65,
                    "question": "Which application-layer protocol is used to retrieve email from a server while leaving messages stored on it?",
                    "options": ["IMAP", "SMTP", "POP3", "FTP"],
                    "correct_index": 0,
                    "explanation": "IMAP keeps mail on the server and syncs state across clients. SMTP sends mail; POP3 typically downloads and removes it."
                },
                {
                    "id": "cn-cp3-3", "trigger_pct": 85,
                    "question": "What security feature does HTTPS add over HTTP?",
                    "options": ["TLS/SSL encryption and server certificate authentication", "Faster packet routing", "Compression of HTML content", "Stateful session tracking"],
                    "correct_index": 0,
                    "explanation": "HTTPS wraps HTTP in TLS, providing encryption (confidentiality), integrity, and server authentication via certificates."
                }
            ]
        },
        {
            "title": "Network Security & Cryptography",
            "objective": "Master cryptographic concepts (symmetric vs asymmetric keys), digital signatures, firewalls, and the RSA algorithm.",
            "exam_angle": "GATE tip: Number theory questions in cryptography frequently ask you to calculate RSA ciphertexts using modular arithmetic.",
            # Served all 135 minutes, including DES/AES/MD5/SHA walkthroughs and
            # an "Interview Questions" segment. Now ends at 32:59, after
            # symmetric and asymmetric key cryptography and hashing.
            "video_id": "C7vmouDOJYM",
            "start_sec": 0,
            "end_sec": 1979,
            "checkpoints": [
                {
                    "id": "cn-cp4-1", "trigger_pct": 30,
                    "question": "In asymmetric-key cryptography, if Alice wants to send a confidential message to Bob, which key should she encrypt it with?",
                    "options": ["Bob's public key", "Alice's private key", "Bob's private key", "Alice's public key"],
                    "correct_index": 0,
                    "explanation": "To ensure confidentiality, encrypt with the recipient's public key so that only the recipient's private key can decrypt it."
                },
                {
                    "id": "cn-cp4-2", "trigger_pct": 65,
                    "question": "How is a digital signature created to guarantee authenticity and non-repudiation of a message sent by Alice?",
                    "options": ["Alice encrypts the message hash with her private key", "Alice encrypts the message with Bob's public key", "Alice encrypts the message hash with Bob's private key", "Alice encrypts the message with a shared symmetric key"],
                    "correct_index": 0,
                    "explanation": "A digital signature is created by hashing the message and encrypting that hash with the sender's (Alice's) private key."
                },
                {
                    "id": "cn-cp4-3", "trigger_pct": 85,
                    "question": "In the RSA algorithm, given primes p = 3 and q = 11, the modulus n = 33, and public exponent e = 7, what is the private key exponent d?",
                    "options": ["3", "7", "11", "9"],
                    "correct_index": 0,
                    "explanation": "Compute phi(n) = (p-1)(q-1) = 2 * 10 = 20. Find d such that (d * e) mod phi(n) = 1. (3 * 7) mod 20 = 21 mod 20 = 1. So d = 3."
                }
            ]
        }
    ]
}
