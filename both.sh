# Start the review app AND the matrix calculator together (Termux).
#   sh ~/review/both.sh
# Review app → http://localhost:8001    Matrix calculator → http://localhost:8000
# Press Ctrl+C once to stop both.
cd ~/review && python app.py --no-open &
REVIEW=$!
trap 'kill $REVIEW 2>/dev/null' EXIT INT TERM
echo "Review app: http://localhost:8001"
cd ~/matrix-calculator && python phone_server.py --no-open
