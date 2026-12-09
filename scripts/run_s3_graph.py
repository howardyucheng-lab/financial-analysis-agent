"""Run the official S3 Company Graph for an already discovered filing."""

from run_s3_mvp import dump, parse_arguments
from s3_workflow.company import build_company_graph


def main(argv=None):
    args = parse_arguments(argv)
    result = {
        "args": args, "question_index": 0, "had_error": False, "trace": (), "question_traces": (),
    }
    try:
        for update in build_company_graph().stream(result, config={"recursion_limit": 100}, stream_mode="values"):
            result = update
    except BaseException as error:
        path = args.output / "workflow-trace.json"
        if "execution" in result and not path.exists():
            dump(path, {"company_nodes": result["trace"], "questions": result["question_traces"],
                        "aborted": type(error).__name__})
        raise
    if result["had_error"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
