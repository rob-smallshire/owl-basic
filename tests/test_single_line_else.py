"""In a single line, a false IF jumps to the next ELSE on the line (#3).

The ELSE can belong to a later IF or even an ON ... GOTO. A block IF
doesn't share an ELSE with a statement on another line.
"""
from conftest import requires_dotnet_toolchain

from owl_basic.analysis import analyse


def test_all_conditions_branch_to_the_same_else():
    program = analyse('IF 0 THEN IF 1 THEN IF 1 PRINT "yes" ELSE PRINT "no"\nEND\n',
                      name="t")
    outer = program.parse_tree.statements[0]
    middle = outer.trueClause[0]
    inner = middle.trueClause[0]
    target = inner.falseClause[0]
    assert set(outer.outEdges) == {middle, target}
    assert set(middle.outEdges) == {inner, target}


def test_if_shares_the_on_default():
    program = analyse(
        'IF 0 THEN ON 1 GOTO 30 ELSE 40\n'
        'IF 0 THEN ON 1 PROCa ELSE PRINT "default"\n'
        'END\nEND\nDEFPROCa\nENDPROC\n', name="t")
    for outer in program.parse_tree.statements[:2]:
        on = outer.trueClause[0]
        assert set(outer.outEdges) == {on, on.outOfRangeStatement}


def test_block_if_skips_the_whole_line_in_its_body():
    program = analyse('IF 0 THEN\nIF 1 PRINT "yes" ELSE PRINT "no"\nENDIF\nEND\n',
                      name="t")
    outer, end = program.parse_tree.statements
    assert set(outer.outEdges) == {outer.trueClause[0], end}


@requires_dotnet_toolchain
def test_only_the_statements_up_to_the_first_failed_test_run(compile_and_run):
    out = compile_and_run(analyse(
        'IF 0 PRINT "skip":IF 1 PRINT "skip" ELSE PRINT "outer"\n'
        'IF 1 PRINT "first":IF 0 PRINT "skip" ELSE PRINT "inner"\n'
        'IF 1 THEN IF 1 PRINT "both" ELSE PRINT "skip"\nEND\n', name="t"))
    assert out.splitlines() == ["outer", "first", "inner", "both"]


@requires_dotnet_toolchain
def test_false_if_jumps_to_the_on_goto_default(compile_and_run):
    out = compile_and_run(analyse(
        'IF 0 THEN ON 1 GOTO 30 ELSE 40\nPRINT "skip"\nEND\nPRINT "default"\nEND\n',
        name="t"))
    assert out.splitlines() == ["default"]


@requires_dotnet_toolchain
def test_if_takes_the_first_else_even_with_another_after_on(compile_and_run):
    out = compile_and_run(analyse(
        'IF 0 THEN ON 1 PROCa ELSE PRINT "first" ELSE PRINT "skip"\n'
        'IF 1 THEN ON 1 PROCa ELSE PRINT "skip"\n'
        'END\nDEFPROCa\nPRINT "called"\nENDPROC\n', name="t"))
    assert out.splitlines() == ["first", "called"]
