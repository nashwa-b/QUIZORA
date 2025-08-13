from pymongo import MongoClient
from bson import ObjectId

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['quizora']
subjects = db.subjects
questions = db.questions

# First, ensure the Data Communication and Networks subject exists
dcn_subject = subjects.find_one({'name': 'Data Communication and Networks'})
if not dcn_subject:
    dcn_subject = subjects.insert_one({
        'name': 'Data Communication and Networks',
        'description': 'Learn about computer networks, protocols, and data communication concepts',
        'is_active': True
    })
    dcn_subject_id = dcn_subject.inserted_id
else:
    dcn_subject_id = dcn_subject['_id']

# Questions to add
dcn_questions = [
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'In the layer hierarchy as the data packers moves from the upper to the lower layers, headers are?',
        'options': [
            'Added',
            'Removed',
            'Rearranged',
            'Modified'
        ],
        'correct_answer': 0,  # Added
        'explanation': 'As data moves down the OSI layers, each layer adds its own header (encapsulation process).'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'Communication between a computer and a keyboard involves Transmission',
        'options': [
            'Automatic',
            'Half-duplex',
            'Full-duplex',
            'Simplex'
        ],
        'correct_answer': 3,  # Simplex
        'explanation': 'Keyboard to computer communication is one-way (simplex) as data flows only from keyboard to computer.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'The is the physical path over which a message travels',
        'options': [
            'Path',
            'Medium',
            'Protocol',
            'Route'
        ],
        'correct_answer': 1,  # Medium
        'explanation': 'The physical medium is the actual path (like cables, wireless signals) through which data travels.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'Communication channel is shared by all the machines on the network in',
        'options': [
            'Broadcast Network',
            'Unicast Network',
            'Multicast Network',
            'None of these'
        ],
        'correct_answer': 0,  # Broadcast Network
        'explanation': 'In a broadcast network, all machines share the same communication channel and can receive all transmitted data.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'HFC contains',
        'options': [
            'Fiber cable',
            'Coaxial cable',
            'Both Fiber cable and Coaxial cable',
            'None of these'
        ],
        'correct_answer': 2,  # Both Fiber cable and Coaxial cable
        'explanation': 'HFC (Hybrid Fiber-Coaxial) contains both fiber optic and coaxial cables in its infrastructure.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'Among the optical-distribution architectures that are essentially switched ethernet is',
        'options': [
            'AON',
            'PON',
            'NON',
            'None of these'
        ],
        'correct_answer': 0,
        'explanation': 'Active Optical Network (AON) is essentially switched ethernet in optical form.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'The number of layers in Internet protocol stack',
        'options': [
            '5',
            '7',
            '6',
            '8'
        ],
        'correct_answer': 0,
        'explanation': 'The Internet protocol stack has 5 layers: Application, Transport, Network, Data Link, and Physical.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'Application layer is implemented in',
        'options': [
            'End System',
            'NIC',
            'Ethernet',
            'None'
        ],
        'correct_answer': 0,
        'explanation': 'The application layer is implemented in the end system (host) where the application programs run.'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'The functionalities of presentation layer includes?',
        'options': [
            'Data Compression',
            'Data Encryption',
            'Data Description',
            'All of the mentioned'
        ],
        'correct_answer': 3,
        'explanation': 'The presentation layer handles data compression, encryption, and description (translation).'
    },
    {
        'subject_id': dcn_subject_id,
        'level': 1,
        'text': 'Which layer provides the services to user?',
        'options': [
            'Application Layer',
            'Session Layer',
            'Presentation Layer',
            'None of these'
        ],
        'correct_answer': 0,
        'explanation': 'The Application layer provides services directly to the user applications.'
    }
]

# Insert questions
for question in dcn_questions:
    existing_question = questions.find_one({
        'subject_id': question['subject_id'],
        'text': question['text']
    })
    
    if not existing_question:
        questions.insert_one(question)
        print(f"Added question: {question['text']}")
    else:
        print(f"Question already exists: {question['text']}")

print("\nAll questions have been added to the Data Communication and Networks subject!") 