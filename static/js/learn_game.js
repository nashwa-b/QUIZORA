// Game state
const gameState = {
    character: {
        element: null,
        width: 50,
        height: 50,
        x: 0,
        y: 0
    },
    tiles: [],
    score: 0,
    correctAnswers: 0,
    streak: 0,
    maxStreak: 0
};

// Game variables
let currentQuestionIndex = 0;
let selectedOptionIndex = -1;

// Initialize game
function initGame() {
    // Initialize character
    gameState.character.element = document.getElementById('character');
    gameState.character.element.style.width = gameState.character.width + 'px';
    gameState.character.element.style.height = gameState.character.height + 'px';
    
    // Position character in the center of the game area
    const gameArea = document.querySelector('.game-area');
    if (gameArea) {
        const gameAreaRect = gameArea.getBoundingClientRect();
        const characterX = (gameAreaRect.width - gameState.character.width) / 2;
        const characterY = (gameAreaRect.height - gameState.character.height) / 2;
        
        gameState.character.element.style.left = characterX + 'px';
        gameState.character.element.style.top = characterY + 'px';
    }
    
    // Show the first question directly
    currentQuestionIndex = 0;
    showQuestion();
    
    // Set up submit button
    document.getElementById('submitButton').addEventListener('click', submitAnswer);
    
    // Set up next button
    document.getElementById('nextButton').addEventListener('click', nextQuestion);
    
    // Log for debugging
    console.log("Game initialized with questions:", window.gameQuestions);
    console.log("First question:", window.gameQuestions[0]);
}

// Show question
function showQuestion() {
    // Reset UI state
    const questionText = document.getElementById('questionText');
    const optionsContainer = document.getElementById('optionsContainer');
    const submitButton = document.getElementById('submitButton');
    const explanationSection = document.getElementById('explanation');
    const nextButton = document.getElementById('nextButton');
    
    // Clear previous content
    questionText.innerHTML = '';
    optionsContainer.innerHTML = '';
    
    // Hide explanation and remove show class
    if (explanationSection) {
        explanationSection.style.display = 'none';
        explanationSection.classList.remove('show');
    }
    
    // Hide next button
    if (nextButton) {
        nextButton.style.display = 'none';
    }
    
    // Get current question
    const currentQuestion = window.gameQuestions[currentQuestionIndex];
    console.log('Current question:', currentQuestion);
    
    // Display question text
    if (currentQuestion.text) {
        questionText.textContent = currentQuestion.text;
    } else if (currentQuestion.question) {
        questionText.textContent = currentQuestion.question;
    } else {
        questionText.textContent = 'Question text not available';
        console.error('Question text not found in:', currentQuestion);
    }
    
    // Display options
    if (currentQuestion.options && Array.isArray(currentQuestion.options)) {
        currentQuestion.options.forEach((option, index) => {
            const button = document.createElement('button');
            button.className = 'option-button';
            button.textContent = option;
            button.dataset.index = index;
            
            button.addEventListener('click', () => {
                // Remove selected class from all options
                document.querySelectorAll('.option-button').forEach(btn => {
                    btn.classList.remove('selected', 'correct', 'incorrect');
                });
                
                // Add selected class to clicked option
                button.classList.add('selected');
                selectedOptionIndex = index;
            });
            
            optionsContainer.appendChild(button);
        });
    } else {
        console.error('Options not found or invalid in:', currentQuestion);
    }
    
    // Enable submit button
    submitButton.disabled = false;
    submitButton.style.display = 'block';
    
    // Update progress bar
    const progress = ((currentQuestionIndex + 1) / window.gameQuestions.length) * 100;
    document.getElementById('progressBar').style.width = progress + '%';
}

// Submit answer
function submitAnswer() {
    console.log("Submit button clicked");
    
    const selectedOption = document.querySelector('.option-button.selected');
    if (!selectedOption) {
        alert('Please select an answer');
        return;
    }
    
    const selectedIndex = parseInt(selectedOption.dataset.index);
    const currentQuestion = window.gameQuestions[currentQuestionIndex];
    console.log("Current question:", currentQuestion);
    console.log("Selected index:", selectedIndex);
    
    // Debug the question structure to find the correct answer field
    console.log("Question structure:", JSON.stringify(currentQuestion));
    
    // Check for different possible correct answer field names
    const correctIndex = currentQuestion.correctIndex !== undefined ? currentQuestion.correctIndex : 
                         currentQuestion.correct_option !== undefined ? currentQuestion.correct_option :
                         currentQuestion.correct_answer !== undefined ? currentQuestion.correct_answer : null;
    
    console.log("Correct index:", correctIndex);
    
    if (correctIndex === null) {
        console.error("Could not find correct answer field in question:", currentQuestion);
        alert("Error: Could not determine the correct answer. Please try again.");
        return;
    }
    
    const isCorrect = selectedIndex === correctIndex;
    
    // Disable submit button and options
    document.getElementById('submitButton').disabled = true;
    document.querySelectorAll('.option-button').forEach(btn => {
        btn.disabled = true;
    });
    
    // First, remove any existing correct/incorrect classes from all options
    document.querySelectorAll('.option-button').forEach(btn => {
        btn.classList.remove('correct', 'incorrect');
    });
    
    // Update score and stats
    if (isCorrect) {
        gameState.score += 2; // 2 marks for each correct answer
        gameState.correctAnswers++;
        gameState.streak++;
        
        // Update max streak if current streak is higher
        if (gameState.streak > gameState.maxStreak) {
            gameState.maxStreak = gameState.streak;
        }
        
        // Update streak display
        document.getElementById('streak').textContent = gameState.streak;
        document.getElementById('streakDisplay').textContent = gameState.streak;
        
        // Update streak progress bar
        const streakProgress = (gameState.streak / 10) * 100;
        document.getElementById('streakProgressBar').style.width = streakProgress + '%';
        
        // Update streak message
        const streakMessage = document.getElementById('streakMessage');
        if (gameState.streak >= 10) {
            streakMessage.textContent = 'Amazing! You\'re on fire!';
        } else if (gameState.streak >= 5) {
            streakMessage.textContent = 'Great job! Keep it up!';
        } else if (gameState.streak >= 3) {
            streakMessage.textContent = 'Nice streak!';
        } else {
            streakMessage.textContent = 'Keep going to build your streak!';
        }
        
        // Check milestones
        document.querySelectorAll('.milestone').forEach(milestone => {
            const value = parseInt(milestone.dataset.value);
            if (gameState.streak >= value) {
                milestone.classList.add('achieved');
            } else {
                milestone.classList.remove('achieved');
            }
        });
        
        // Show success message and highlight correct answer in green
        selectedOption.classList.remove('selected');
        selectedOption.classList.add('correct');
    } else {
        // Reset streak on incorrect answer
        gameState.streak = 0;
        document.getElementById('streak').textContent = '0';
        document.getElementById('streakDisplay').textContent = '0';
        document.getElementById('streakProgressBar').style.width = '0%';
        document.getElementById('streakMessage').textContent = 'Streak reset. Try again!';
        
        // Show error message and highlight wrong answer in red
        selectedOption.classList.remove('selected');
        selectedOption.classList.add('incorrect');
        
        // Highlight correct answer in green
        const correctOption = document.querySelectorAll('.option-button')[correctIndex];
        if (correctOption) {
            correctOption.classList.add('correct');
            // Make sure the correct answer is visible
            correctOption.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
            console.error("Could not find correct option element at index:", correctIndex);
        }
    }
    
    // Update score display
    document.getElementById('score').textContent = gameState.score;
    document.getElementById('correct').textContent = gameState.correctAnswers;
    
    // Show explanation immediately after submitting
    const explanationSection = document.getElementById('explanation');
    const explanationText = document.getElementById('explanationText');
    
    console.log("Explanation section:", explanationSection);
    console.log("Explanation text:", explanationText);
    console.log("Question explanation:", currentQuestion.explanation);
    
    if (currentQuestion.explanation) {
        explanationText.textContent = currentQuestion.explanation;
        explanationSection.style.display = 'block';
        
        // Add a small delay before adding the show class for the animation
        setTimeout(() => {
            explanationSection.classList.add('show');
            // Make sure the explanation is visible
            explanationSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 50);
    }
    
    // Show next button
    const nextButton = document.getElementById('nextButton');
    
    if (nextButton) {
        nextButton.style.display = 'block';
    }
}

// Next question
function nextQuestion() {
    // Hide explanation with animation
    const explanationSection = document.getElementById('explanation');
    if (explanationSection) {
        explanationSection.classList.remove('show');
        setTimeout(() => {
            explanationSection.style.display = 'none';
        }, 300);
    }
    
    // Move to next question
    currentQuestionIndex++;
    
    // Check if game is complete
    if (currentQuestionIndex >= window.gameQuestions.length) {
        completeGame();
    } else {
        // Show next question
        showQuestion();
    }
}

// Complete game
function completeGame() {
    // Show score screen
    const gameContainer = document.querySelector('.game-container');
    const scoreScreen = document.getElementById('scoreScreen');
    
    // Update score details
    document.getElementById('finalScore').textContent = gameState.score;
    document.getElementById('finalCorrect').textContent = gameState.correctAnswers;
    document.getElementById('finalStreak').textContent = gameState.maxStreak;
    
    // Hide game container and show score screen
    gameContainer.style.display = 'none';
    scoreScreen.style.display = 'block';
    
    // Set up feedback form submission
    const feedbackForm = document.getElementById('feedbackForm');
    feedbackForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        // Get feedback data
        const difficulty = document.querySelector('input[name="difficulty"]:checked')?.value || null;
        const enjoyment = document.querySelector('input[name="enjoyment"]:checked')?.value || null;
        const comments = document.getElementById('feedbackText').value;
        
        // Send feedback to server
        fetch(window.completeGameUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                subject_id: window.subjectId,
                score: gameState.score,
                level: window.level,
                feedback: {
                    difficulty: difficulty,
                    enjoyment: enjoyment,
                    comments: comments
                }
            }),
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Show success message
                const feedbackSection = document.querySelector('.feedback-section');
                feedbackSection.innerHTML = `
                    <div class="feedback-success">
                        <i class="fas fa-check-circle"></i>
                        <h3>Thank You!</h3>
                        <p>Your feedback has been submitted successfully.</p>
                    </div>
                `;
                
                // Redirect to subjects page after a delay
                setTimeout(() => {
                    window.location.href = window.adventureSubjectsUrl;
                }, 2000);
            } else {
                alert('Error submitting feedback: ' + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error submitting feedback. Please try again.');
        });
    });
    
    // Set up complete game button
    document.getElementById('completeGameButton').addEventListener('click', function() {
        // If feedback form is not submitted, submit it automatically
        if (!document.querySelector('.feedback-success')) {
            feedbackForm.dispatchEvent(new Event('submit'));
        } else {
            // Redirect to subjects page
            window.location.href = window.adventureSubjectsUrl;
        }
    });
}

// Initialize game when DOM is loaded
document.addEventListener('DOMContentLoaded', initGame); 