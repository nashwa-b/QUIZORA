# Data Flow Diagrams for Quiz Application

## Level 0 (Context Diagram)

```
+------------------------------------------+
|                                          |
|  +------------------------------------+  |
|  |                                    |  |
|  |           Quiz Application         |  |
|  |                                    |  |
|  +------------------------------------+  |
|                                          |
|  +----------------+    +----------------+ |
|  |                |    |                | |
|  |   User         |<-->|   Database     | |
|  |                |    |                | |
|  +----------------+    +----------------+ |
|                                          |
+------------------------------------------+
```

## Level 1 DFD

```
+------------------------------------------+
|                                          |
|  +----------------+    +----------------+ |
|  |                |    |                | |
|  |   User         |<-->|   Authentication| |
|  |                |    |   Process      | |
|  +----------------+    +----------------+ |
|                          |                |
|                          v                |
|  +----------------+    +----------------+ |
|  |                |    |                | |
|  |   Game Process |<-->|   Question     | |
|  |                |    |   Management   | |
|  +----------------+    +----------------+ |
|                          |                |
|                          v                |
|  +----------------+    +----------------+ |
|  |                |    |                | |
|  |   Score &      |<-->|   Feedback     | |
|  |   Achievement  |    |   Collection   | |
|  +----------------+    +----------------+ |
|                          |                |
|                          v                |
|  +----------------+    +----------------+ |
|  |                |    |                | |
|  |   Challenge    |<-->|   Database     | |
|  |   System       |    |                | |
|  +----------------+    +----------------+ |
|                                          |
+------------------------------------------+
```

## Data Flow Descriptions

### Level 0 DFD Description
- The Level 0 DFD shows the Quiz Application as a single process interacting with two external entities: User and Database.
- The User entity represents the students/learners who interact with the application.
- The Database entity represents the MongoDB database that stores all application data.
- Bidirectional arrows indicate data flow in both directions between the entities and the system.

### Level 1 DFD Description
1. **Authentication Process**:
   - Handles user registration and login
   - Manages user sessions and security
   - Data flows: User credentials, authentication status

2. **Game Process**:
   - Manages the quiz game interface
   - Handles question display and answer submission
   - Data flows: Questions, user answers, game state

3. **Question Management**:
   - Retrieves questions from the database
   - Organizes questions by subject and level
   - Data flows: Question data, subject information

4. **Score & Achievement**:
   - Tracks user performance
   - Awards achievements based on performance
   - Data flows: Score data, achievement status

5. **Feedback Collection**:
   - Collects user feedback after completing levels
   - Stores feedback in the database
   - Data flows: Feedback data, user ratings

6. **Challenge System**:
   - Manages challenges between users
   - Handles challenge creation and responses
   - Data flows: Challenge data, challenge status

7. **Database**:
   - Stores all application data
   - Manages data persistence
   - Data flows: User data, question data, session data, achievement data, challenge data 