from flask import Flask, render_template, request
from flask import Flask, render_template, request
from simpleeval import simple_eval

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def calculate():
    result = ''
    if request.method == 'POST':
        expression = request.form['expression']
        try:
            result = simple_eval(expression)
        except Exception as e:
            result = f"Error: {e}"
    return render_template('index.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)
