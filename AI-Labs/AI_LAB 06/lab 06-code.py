# -------------------------------
# Knowledge Base
# -------------------------------
class KnowledgeBase:
    def __init__(self):
        self.sentences = []

    def add(self, sentence):
        self.sentences.append(sentence)

    # Extract symbols for model checking
    def get_symbols(self):
        symbols = []
        for sentence in self.sentences:
            parts = sentence.replace("(", "").replace(")", "").split()
            for part in parts:
                if part.isalpha() and part not in ["and", "or", "not"]:
                    if part not in symbols:
                        symbols.append(part)
        return symbols

# -------------------------------
# CNF Conversion
# -------------------------------
class CNFConverter:
    def eliminate_biconditional(self, sentence):
        if "<=>" in sentence:
            parts = sentence.split("<=>", 1)
            left = parts[0].strip()
            right = parts[1].strip()
            return f"({left} => {right}) and ({right} => {left})"
        return sentence

    def eliminate_implication(self, sentence):
        if "=>" in sentence:
            parts = sentence.split("=>", 1)
            P = parts[0].strip()
            Q = parts[1].strip()
            return f"not {P} or {Q}"
        return sentence

    def move_not_inward(self, sentence):
        while "not (" in sentence:
            start = sentence.find("not (")
            end = sentence.find(")", start)
            inner = sentence[start+5:end]
            if "and" in inner:
                left, right = inner.split("and")
                replacement = f"(not {left.strip()} or not {right.strip()})"
            elif "or" in inner:
                left, right = inner.split("or")
                replacement = f"(not {left.strip()} and not {right.strip()})"
            else:
                replacement = f"not {inner.strip()}"
            sentence = sentence[:start] + replacement + sentence[end+1:]
        sentence = sentence.replace("not not", "")
        return sentence

    def distribute_or_over_and(self, sentence):
        # naive handling, may need further enhancement for complex expressions
        if "or (" in sentence and "and" in sentence:
            parts = sentence.split("or", 1)
            A = parts[0].strip()
            rest = parts[1].strip().replace("(", "").replace(")", "")
            B, C = rest.split("and")
            return f"({A} or {B.strip()}) and ({A} or {C.strip()})"
        return sentence

    def to_cnf(self, sentence):
        sentence = self.eliminate_biconditional(sentence)
        sentence = self.eliminate_implication(sentence)
        sentence = self.move_not_inward(sentence)
        sentence = self.distribute_or_over_and(sentence)
        return sentence

# -------------------------------
# Resolution Prover
# -------------------------------
class ResolutionProver:
    def get_literals(self, clause):
        return [literal.strip() for literal in clause.split("or")]

    def negate(self, literal):
        if literal.startswith("not "):
            return literal[4:]
        return "not " + literal

    def resolve(self, clause1, clause2):
        literals1 = self.get_literals(clause1)
        literals2 = self.get_literals(clause2)
        resolvents = []

        for l1 in literals1:
            for l2 in literals2:
                if l1 == self.negate(l2):
                    new_clause = [x for x in literals1 if x != l1] + [x for x in literals2 if x != l2]
                    new_clause = list(set(new_clause))
                    if len(new_clause) == 0:
                        return ["EMPTY"]
                    resolvents.append(" or ".join(new_clause))
        return resolvents

    def prove(self, kb, query):
        clauses = kb.sentences.copy()
        if query.startswith("not "):
            clauses.append(query[4:])
        else:
            clauses.append("not " + query)

        new = []
        iteration = 0
        while True:
            iteration += 1
            if iteration > 50:
                print("Stopped resolution after 50 iterations")
                return False

            n = len(clauses)
            for i in range(n):
                for j in range(i + 1, n):
                    resolvents = self.resolve(clauses[i], clauses[j])
                    if "EMPTY" in resolvents:
                        return True
                    for clause in resolvents:
                        if clause not in clauses and clause not in new:
                            new.append(clause)
            if all(c in clauses for c in new):
                return False
            clauses.extend(new)

# -------------------------------
# Model Checking Functions
# -------------------------------
def extract_symbols(kb, query):
    symbols = []
    for sentence in kb.sentences:
        parts = sentence.replace("(", "").replace(")", "").split()
        for part in parts:
            if part.isalpha() and part not in ["and", "or", "not"]:
                if part not in symbols:
                    symbols.append(part)
    for char in query:
        if char.isalpha() and char not in symbols:
            symbols.append(char)
    return symbols

def generate_models(symbols):
    if len(symbols) == 0:
        return [{}]
    rest_models = generate_models(symbols[1:])
    models = []
    for model in rest_models:
        m_true = model.copy()
        m_true[symbols[0]] = True
        m_false = model.copy()
        m_false[symbols[0]] = False
        models.append(m_true)
        models.append(m_false)
    return models

def evaluate(sentence, model):
    sentence = sentence.strip()

    # Base case: single symbol
    if sentence in model:
        return model[sentence]

    # Handle parentheses
    if sentence.startswith("(") and sentence.endswith(")"):
        return evaluate(sentence[1:-1], model)

    # Find main operator outside parentheses
    depth = 0
    for i, c in enumerate(sentence):
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif depth == 0:
            if sentence[i:i+3] == "and":
                left = sentence[:i].strip()
                right = sentence[i+3:].strip()
                return evaluate(left, model) and evaluate(right, model)
            elif sentence[i:i+2] == "or":
                left = sentence[:i].strip()
                right = sentence[i+2:].strip()
                return evaluate(left, model) or evaluate(right, model)

    # Handle NOT
    if sentence.startswith("not "):
        return not evaluate(sentence[4:], model)

    return model.get(sentence, False)

def model_check(kb, query):
    symbols = extract_symbols(kb, query)
    models = generate_models(symbols)
    for model in models:
        kb_true = True
        for sentence in kb.sentences:
            if not evaluate(sentence, model):
                kb_true = False
                break
        if kb_true:
            if not evaluate(query, model):
                return False
    return True

# -------------------------------
# File Handling
# -------------------------------
def read_kb(filename):
    kb = KnowledgeBase()
    with open(filename, "r") as file:
        for line in file:
            sentence = line.strip()
            if sentence != "":
                kb.add(sentence)
    return kb

def read_query(filename):
    with open(filename, "r") as file:
        return file.readline().strip()

def write_output(results, filename="output.txt"):
    output = "Inference Results:\n-------------------\n"
    for method, result in results.items():
        output += f"{method}: {result}\n"
    print(output)
    with open(filename, "w") as f:
        f.write(output)

# -------------------------------
# Main Program
# -------------------------------
def main():
    kb = read_kb("knowledge_base.txt")
    query = read_query("query.txt")

    converter = CNFConverter()
    kb.sentences = [converter.to_cnf(s) for s in kb.sentences]
    query = converter.to_cnf(query)

    results = {}

    # Model Checking
    results["Model Checking"] = model_check(kb, query)

    # Resolution
    prover = ResolutionProver()
    results["Resolution"] = prover.prove(kb, query)

    write_output(results)

if __name__ == "__main__":
    main()