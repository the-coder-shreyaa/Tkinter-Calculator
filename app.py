from flask import Flask, render_template, request, jsonify
import ast
import operator

app = Flask(__name__)

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}

def safe_calculate(expression):
    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](evaluate(node.operand))
        raise ValueError("Invalid expression")

    return evaluate(tree)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/calculate", methods=["POST"])
def calculate():
    try:
        expression = request.json.get("expression", "")
        if not expression or len(expression) > 100:
            raise ValueError()
        result = safe_calculate(expression)
        return jsonify(result=str(result))
    except ZeroDivisionError:
        return jsonify(error="Cannot divide by zero"), 400
    except Exception:
        return jsonify(error="Invalid calculation"), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)