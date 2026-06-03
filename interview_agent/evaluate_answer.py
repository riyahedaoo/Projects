import os
import openai
openai.api_key = os.getenv("OPENAI_API_KEY")



def evaluate_answer(question, user_answer):
    system_prompt = """
    You are a Data Science interviewer. You are given a question and a candidate's answer.
    Your job is to evaluate the answer, give a score from 1 to 10, and explain why you gave that score.
    Be objective and concise. Consider correctness, completeness, and clarity. Don't be very strict though. 
    Respond in the sense that you are the interviwer and the candidate has given this answer and you are giving the feedback to user directly. 
    Return result as: "I'd like to give your answer a score of X out of 10. The reason being...."
    """

    prompt = f"Question: {question}\nCandidate Answer: {user_answer}\nEvaluate the answer."

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
    )

    reply = response['choices'][0]['message']['content']
    return reply
    # return "Your answer is correct."

evaluate_answer('Explain the difference between bias and variance.', 'bias is the inability of a model to capture true relationship whereas variance is the amount by which the fitted value differs from the actual value')