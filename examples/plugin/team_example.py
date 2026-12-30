def check(name, source):
    if name.endswith(".py"):
        for line, text in enumerate(source.splitlines(), 1):
            if "# TODO migrate" in text:
                yield line
