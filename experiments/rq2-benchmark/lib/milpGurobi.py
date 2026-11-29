"""
Run the AAAI MILP (MILP/, Leyton-Brown et al. 2022, unmodified) with Gurobi instead of CPLEX.

MILP/iter_solve.py only touches CPLEX through MILP/lp_solver.py solve(): read the .lp file it wrote,
solve it (optionally warm-started from the previous .sol), write a CPLEX XML solution file and a
_status.json. analyze_sol.parse_solution then reads <variables><variable name= value=/> from that XML.
`solve` below does the same with Gurobi (which reads CPLEX LP format), and `main` installs it as the
`lp_solver` module before running iter_solve.py's command line, so MILP/ itself is untouched.

Usage (paths in the MILP config are relative to the working directory, so run from there):
    cd MILP && ../.venv/bin/python ../experiments/rq2-benchmark/milpGurobi.py --config_file toy_config.yml \
        --add_soft_constraints --output_files_prefix ./results/toy
"""

import json
import os
import runpy
import sys
import time
import types
import xml.etree.ElementTree as et
from pathlib import Path

import gurobipy as gp
import numpy as np

MILP_DIR = Path(__file__).resolve().parents[2] / "MILP"


def _readCplexSolution(path):
    """{name: value} from a CPLEX-style XML solution (what lp_solver.solve writes)."""
    return {v.attrib["name"]: float(v.attrib["value"])
            for variables in et.parse(path).getroot().iter("variables") for v in variables.iter("variable")}


def _writeCplexSolution(model, path):
    root = et.Element("CPLEXSolution", version="1.2")
    et.SubElement(root, "header", objectiveValue=repr(model.ObjVal),
                  solutionStatusString=_statusString(model))
    variables = et.SubElement(root, "variables")
    for index, var in enumerate(model.getVars()):
        et.SubElement(variables, "variable", name=var.VarName, index=str(index), value=repr(var.X))
    et.ElementTree(root).write(path)


def _statusString(model):
    names = {gp.GRB.OPTIMAL: "integer optimal solution", gp.GRB.TIME_LIMIT: "time limit exceeded",
             gp.GRB.INFEASIBLE: "integer infeasible"}
    return names.get(model.Status, f"gurobi status {model.Status}")


def solve(problem_path=None, solution_file=None, warm_start=None, abstol=None, relative_mip_gap=None):
    """Gurobi stand-in for MILP/lp_solver.py solve(); same arguments, files and return value."""
    if problem_path is None:
        raise ValueError("must provide path to problem")
    if solution_file is None:
        solution_file = problem_path.replace(".lp", ".sol")
    start = time.time()
    try:
        model = gp.read(problem_path)
        model.Params.LogFile = problem_path.replace(".lp", "_gurobi.log")
        model.Params.LogToConsole = 0
        if abstol is not None:
            model.Params.MIPGapAbs = abstol
        if relative_mip_gap:
            model.Params.MIPGap = relative_mip_gap
        if warm_start is not None:
            if not os.path.exists(warm_start):
                raise ValueError(f"File {warm_start} should be a solution file. But does not exist?")
            values = _readCplexSolution(warm_start)
            for var in model.getVars():
                if var.VarName in values:
                    var.Start = values[var.VarName]
        model.optimize()
        status, statusString, objective = model.Status, _statusString(model), model.ObjVal
        _writeCplexSolution(model, solution_file)
        print(f"Status {status}: {statusString}\nObjective {objective}\nWrote solution to {solution_file}")
    except (gp.GurobiError, AttributeError) as error:  # AttributeError: no incumbent (ObjVal/X unavailable)
        print(error)
        status, statusString, objective = "1217", "Infeasible", -10000000
        print("Infeasible, no solution to write!")
    with open(problem_path.replace(".lp", "_status.json"), "w") as handle:
        handle.write(json.dumps({"time": time.time() - start, "status": f"{status}: {statusString}",
                                 "objective": objective}))
    return solution_file


def main(argv=None):
    """
    Run a MILP/ script's command line (iter_solve.py by default; pass another MILP script name such as
    data_generator.py as the first argument) with this module standing in for lp_solver.
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    script = argv.pop(0) if argv and argv[0].endswith(".py") else "iter_solve.py"
    # MILP/ targets NumPy 1.x (Python 3.7); base_ilp.py calls np.round_, removed in NumPy 2.0.
    if "round_" not in np.__dict__:
        np.round_ = np.round
    shim = types.ModuleType("lp_solver")
    shim.solve = solve
    sys.modules["lp_solver"] = shim
    if str(MILP_DIR) not in sys.path:
        sys.path.insert(0, str(MILP_DIR))
    sys.argv = [str(MILP_DIR / script)] + argv
    runpy.run_path(str(MILP_DIR / script), run_name="__main__")


if __name__ == "__main__":
    main()
