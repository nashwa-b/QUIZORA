# Algorithms for Quiz Application

## 1. User Authentication Algorithm

```
Algorithm: User Authentication
Input: User credentials (email, password)
Output: Authentication status (success/failure)

1. Start
2. Receive user credentials (email, password)
3. Validate email format
   a. If email format is invalid
      i. Return error message
      ii. Go to step 2
4. Check if user exists in database
   a. If user not found
      i. Return "User not found" error
      ii. Go to step 2
5. Verify password hash
   a. If password is incorrect
      i. Return "Invalid password" error
      ii. Go to step 2
6. Create user session
7. Return authentication success
8. End
```

## 2. Question Selection Algorithm

```
Algorithm: Question Selection
Input: Subject ID, difficulty level, user performance history
Output: Selected question set

1. Start
2. Retrieve all questions for the given subject
3. Filter questions by difficulty level
4. If user has performance history
   a. Exclude questions previously answered correctly
   b. Prioritize questions previously answered incorrectly
5. If filtered question pool is empty
   a. Reset filters and use all questions
6. Randomly select questions up to the required count
7. Return selected question set
8. End
```

## 3. Answer Evaluation Algorithm

```
Algorithm: Answer Evaluation
Input: User answer, correct answer, time taken
Output: Score, feedback

1. Start
2. Compare user answer with correct answer
   a. If answers match
      i. Set score based on time taken
         - Fast answer (under 10 seconds): 10 points
         - Medium answer (10-20 seconds): 7 points
         - Slow answer (over 20 seconds): 5 points
      ii. Set feedback to "Correct!"
      iii. Increment streak counter
   b. If answers don't match
      i. Set score to 0
      ii. Set feedback to "Incorrect. The correct answer is: [correct answer]"
      iii. Reset streak counter to 0
3. Update user's total score
4. Return score and feedback
5. End
```

## 4. Achievement Award Algorithm

```
Algorithm: Achievement Award
Input: User performance metrics
Output: Newly awarded achievements

1. Start
2. Retrieve user's current achievements
3. Check for new achievements based on:
   a. Total score thresholds
   b. Streak milestones
   c. Subject mastery levels
   d. Time-based achievements
4. For each new achievement:
   a. Add achievement to user's profile
   b. Send notification to user
5. Return list of newly awarded achievements
6. End
```

## 5. Challenge Creation Algorithm

```
Algorithm: Challenge Creation
Input: Challenger user ID, target user ID, subject ID, difficulty level
Output: Challenge ID

1. Start
2. Validate both users exist and are active
3. Check if target user has completed the subject
4. Generate a unique challenge ID
5. Create challenge record with:
   a. Challenge ID
   b. Challenger user ID
   c. Target user ID
   d. Subject ID
   e. Difficulty level
   f. Creation timestamp
   g. Expiration timestamp (7 days from creation)
6. Send notification to target user
7. Return challenge ID
8. End
```

## 6. Feedback Collection Algorithm

```
Algorithm: Feedback Collection
Input: User ID, subject ID, difficulty rating, enjoyment rating, comments
Output: Feedback submission status

1. Start
2. Validate user ID and subject ID
3. Validate ratings are within acceptable range (1-5)
4. Create feedback record with:
   a. User ID
   b. Subject ID
   c. Difficulty rating
   d. Enjoyment rating
   e. Comments
   f. Submission timestamp
5. Store feedback in database
6. Update subject statistics based on feedback
7. Return submission success status
8. End
```

## 7. Game State Management Algorithm

```
Algorithm: Game State Management
Input: User ID, subject ID, current question index, answers
Output: Updated game state

1. Start
2. Load current game state from session
3. Update game state with:
   a. Current question index
   b. User answers
   c. Time spent on each question
   d. Score
   e. Streak
4. Save updated game state to session
5. Return updated game state
6. End
```

## 8. Subject Progress Tracking Algorithm

```
Algorithm: Subject Progress Tracking
Input: User ID, subject ID, question results
Output: Updated subject progress

1. Start
2. Retrieve user's current progress for the subject
3. Update progress metrics:
   a. Questions attempted
   b. Questions correct
   c. Average time per question
   d. Mastery level calculation
4. Check if subject is completed
   a. If completed and not previously marked
      i. Award subject completion achievement
      ii. Update user's completed subjects list
5. Save updated progress to database
6. Return updated progress
7. End
```

## 9. Leaderboard Generation Algorithm

```
Algorithm: Leaderboard Generation
Input: Time period (daily, weekly, all-time), subject ID (optional)
Output: Sorted leaderboard

1. Start
2. Determine time range based on period
3. Query user scores within time range
   a. If subject ID provided, filter by subject
4. Sort users by:
   a. Total score (primary)
   b. Streak (secondary)
   c. Time spent (tertiary)
5. Limit results to top 100 users
6. Return sorted leaderboard
7. End
```

## 10. Adaptive Difficulty Algorithm

```
Algorithm: Adaptive Difficulty
Input: User ID, subject ID, performance history
Output: Recommended difficulty level

1. Start
2. Retrieve user's performance history for the subject
3. Calculate performance metrics:
   a. Average score
   b. Completion rate
   c. Time per question
4. Determine current difficulty level
5. Adjust difficulty based on performance:
   a. If average score > 80% and completion rate > 90%
      i. Increase difficulty level
   b. If average score < 50% or completion rate < 60%
      i. Decrease difficulty level
6. Ensure difficulty is within valid range (1-5)
7. Return recommended difficulty level
8. End
``` 