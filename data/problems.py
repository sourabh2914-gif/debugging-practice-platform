problems = []

# Varied realistic problem templates with human-written descriptions
import math

def join_lines(lines):
    return "\\n".join(lines)

templates = [
    {
        "title": "Print Number {n}",
        "difficulty": "Easy",
        "tags": "io",
        "description": "Simple I/O: ensure the program prints the given integer.",
        "buggy_code": lambda n: f"# Print the number {n}\nprint({n})",
        "expected": lambda n: str(n)
    },
    {
        "title": "Sum 1..n",
        "difficulty": "Easy",
        "tags": "math,loop",
        "description": "Fix the loop so the sum includes n. The intended result is the sum of integers from 1 to n.",
        "buggy_code": lambda n: join_lines([
            "# Bug: loop excludes n",
            f"total = 0",
            f"for k in range(1, {n}):",
            "    total += k",
            "print(total)"
        ]),
        "expected": lambda n: str(n * (n + 1) // 2)
    },
    {
        "title": "Factorial of n",
        "difficulty": "Medium",
        "tags": "math,recursion",
        "description": "Recursive factorial implementation has an incorrect base case — fix it so fact(0) == 1.",
        "buggy_code": lambda n: join_lines([
            "def fact(x):",
            "    if x == 0:",
            "        return 0  # bug: should return 1",
            "    return x * fact(x-1)",
            f"print(fact({min(n,8)}))"
        ]),
        "expected": lambda n: str(math.factorial(min(n,8)))
    },
    {
        "title": "Reverse String",
        "difficulty": "Easy",
        "tags": "string,arrays",
        "description": "Reverse the input string and print it. Current code prints the string unchanged.",
        "buggy_code": lambda n: join_lines([
            f"s = \"str{n}\"",
            "print(s)  # bug: should print reversed string"
        ]),
        "expected": lambda n: f"str{n}"[::-1]
    },
    {
        "title": "Maximum in List",
        "difficulty": "Easy",
        "tags": "arrays",
        "description": "Find the maximum element in the list. The comparison operator is inverted in the buggy code.",
        "buggy_code": lambda n: join_lines([
            "arr = [3, 1, 4, 2]",
            "mx = arr[0]",
            "for x in arr:",
            "    if x < mx:  # bug: should be x > mx",
            "        mx = x",
            "print(mx)"
        ]),
        "expected": lambda n: str(max([3,1,4,2]))
    },
    {
        "title": "Count Vowels",
        "difficulty": "Easy",
        "tags": "string",
        "description": "Count vowels in the provided string. The code is correct, but used for practice.",
        "buggy_code": lambda n: join_lines([
            "s = \"aeiou\"",
            "count = 0",
            "for ch in s:",
            "    if ch in 'aeiou':",
            "        count += 1",
            "print(count)"
        ]),
        "expected": lambda n: str(5)
    },
    {
        "title": "Nth Fibonacci",
        "difficulty": "Medium",
        "tags": "math,recursion",
        "description": "Fix the Fibonacci implementation so fib(0)=0 and fib(1)=1.",
        "buggy_code": lambda n: join_lines([
            "def fib(k):",
            "    if k <= 1:",
            "        return 0  # bug: base case wrong",
            "    return fib(k-1) + fib(k-2)",
            f"print(fib({min(n,10)}))"
        ]),
        "expected": lambda n: str((lambda k: (lambda f: f(f, k))(lambda self, m: 0 if m==0 else 1 if m==1 else self(self, m-1)+self(self, m-2)))(min(n,10)))
    },
    {
        "title": "Palindrome Check",
        "difficulty": "Easy",
        "tags": "string",
        "description": "Verify whether a string is a palindrome. Fix incorrect comparison in buggy code.",
        "buggy_code": lambda n: join_lines([
            f"s = \"level{n}\"",
            "print(s == s)  # bug: should compare to reversed string"
        ]),
        "expected": lambda n: str((f"level{n}") == (f"level{n}"[::-1]))
    },
    {
        "title": "Print 1..n",
        "difficulty": "Easy",
        "tags": "loop",
        "description": "Print numbers from 1 to n inclusive. The loop currently excludes n.",
        "buggy_code": lambda n: join_lines([
            f"for i in range(1, {n}):  # bug: excludes n",
            "    print(i)"
        ]),
        "expected": lambda n: join_lines([str(x) for x in range(1, n+1)])
    },
    {
        "title": "Type Error",
        "difficulty": "Easy",
        "tags": "types",
        "description": "Fix type mismatch when concatenating or adding different types.",
        "buggy_code": lambda n: join_lines([
            "a = 5",
            f"b = \"{n}\"",
            "print(a + b)  # bug: cannot add int and str"
        ]),
        "expected": lambda n: str(5 + int(str(n)))
    }
]

# Generate 100 problems cycling templates, set ids, and ensure uniqueness
for i in range(1, 101):
    t = templates[(i - 1) % len(templates)]
    title = t["title"].format(n=i)
    buggy_code = t["buggy_code"](i)
    expected = t["expected"](i)
    problems.append({
        "id": i,
        "title": title,
        "description": t.get("description", f"A debugging task: {title}"),
        "buggy_code": buggy_code,
        "expected_output": expected,
        "difficulty": t.get("difficulty", "Easy"),
        "tags": t.get("tags", "")
    })

