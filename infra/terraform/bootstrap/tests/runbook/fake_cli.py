#!/usr/bin/env -S python3 -I
# Copyright 2026 Chathuranga Sudusinghe
# SPDX-License-Identifier: Apache-2.0
"""Offline stand-in for the aws and terraform commands in the bootstrap runbook.

test_runbook.py links it as "aws" and "terraform". Object versions live in the
JSON file named by FAKE_STORE. It opens no network connection and models only
the documented behavior that the runbook relies on, not AWS itself.
"""
import json
import os
import sys
import time

METADATA = ".terraform/terraform.tfstate"


def load(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save(path, value):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(value, file)


def log(line):
    with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as file:
        file.write(line + "\n")


def unsupported():
    sys.exit("fake_cli: unsupported command: " + " ".join(sys.argv))


def option(args, name):
    return args[args.index(name) + 1] if name in args else None


def put(key, body, marker=False):
    store = load(os.environ["FAKE_STORE"])
    for item in store:
        if item["Key"] == key:
            item["IsLatest"] = False
    store.append({"Key": key, "VersionId": f"new{len(store)}", "IsLatest": True, "body": body, "marker": marker})
    save(os.environ["FAKE_STORE"], store)


def find(**wanted):
    for item in load(os.environ["FAKE_STORE"]):
        if not item["marker"] and all(item[name] == value for name, value in wanted.items()):
            return item
    sys.exit("fake_cli: no such object")


def aws(args):
    if args[:2] == ["iam", "simulate-principal-policy"]:
        prefix = f"arn:aws:iam::{os.environ['ACCOUNT_ID']}:role/vora-platform-"
        source = option(args, "--policy-source-arn")
        role = source.removeprefix(prefix)
        if not source.startswith(prefix) or role not in ("plan", "audit", "deploy"):
            unsupported()
        request = f"{role} {option(args, '--action-names')}"
        log(f"aws simulate {request} {option(args, '--resource-arns')}")
        if os.environ.get("FAKE_SIMULATOR_FAILS"):
            sys.exit(254)
        request += " " + option(args, "--resource-arns")
        for decision in ("allowed", "implicitDeny"):
            if request in os.environ.get("FAKE_" + decision, "").split(","):
                print(decision)
                return
        print(os.environ.get("FAKE_DECISION", "explicitDeny"))
        return
    if args[0] != "s3api" or option(args, "--expected-bucket-owner") != os.environ["ACCOUNT_ID"]:
        unsupported()
    operation, key = args[1], option(args, "--key")
    log(f"aws {operation} {key or option(args, '--prefix')}")
    if operation == "list-object-versions":
        if os.environ.get("FAKE_LIST_FAILS"):
            sys.exit(254)
        found = [item for item in load(os.environ["FAKE_STORE"]) if item["Key"].startswith(option(args, "--prefix"))]

        def entries(marker):
            fields = ("Key", "VersionId", "IsLatest")
            return [{name: item[name] for name in fields} for item in found if item["marker"] is marker] or None

        print(json.dumps({
            "Versions": entries(False), "DeleteMarkers": entries(True),
            "NextToken": os.environ.get("FAKE_NEXT_TOKEN"), "IsTruncated": None,
        }))
    elif operation == "get-object":
        if os.environ.get("FAKE_GET_FAILS"):
            sys.exit(254)
        with open(args[-1], "w", encoding="utf-8") as file:
            file.write(find(Key=key, VersionId=option(args, "--version-id"))["body"])
    elif operation == "copy-object":
        source, version = option(args, "--copy-source").split("/", 1)[1].split("?versionId=")
        put(key, find(Key=source, VersionId=version)["body"])
    else:
        unsupported()


def init(args):
    log("terraform " + " ".join(args))
    os.makedirs(".terraform", exist_ok=True)
    if not any(item.startswith("-backend-config=") for item in args):
        return
    config = {"profile": None, "endpoints": {"s3": None}}
    settings = [item.removeprefix("-backend-config=") for item in args if item.startswith("-backend-config=")]
    if settings == ["backend.tfbackend"]:
        with open("backend.tfbackend", encoding="utf-8") as file:
            settings = list(file)
    for line in settings:
        name, value = (part.strip() for part in line.split("=", 1))
        # On the command line, text has no quotes.
        config[name] = value if name in ("bucket", "key", "region") and value[:1] != '"' else json.loads(value)
    config["key"] = os.environ.get("FAKE_EFFECTIVE_KEY") or config["key"]
    save(METADATA, {
        "version": 3, "terraform_version": "1.17.3",
        "backend": {"type": "s3", "hash": 1, "config": config},
    })
    if "-migrate-state" in args:
        # Terraform 1.17.3 stored a new lineage and serial 1 when it migrated into an
        # empty key, as observed in AWS on 2026-12-27.
        put(config["key"], json.dumps({**load("terraform.tfstate"), "lineage": "MIGRATED", "serial": 1}))


def plan(args):
    log("terraform plan")
    # As in S3, each state key has its own lock.
    path = "local"
    if os.path.exists(METADATA):
        config = load(METADATA)["backend"]["config"]
        path = f"{config['bucket']}/{os.environ.get('FAKE_LOCK_KEY') or config['key']}"
    lock = os.environ["FAKE_LOG"] + "." + path.replace("/", "_")
    if not os.environ.get("FAKE_NO_LOCK"):
        try:
            os.mkdir(lock)
        except FileExistsError:
            reason = os.environ.get("FAKE_LOCK_ERROR", "PreconditionFailed")
            print(f"Error: Error acquiring the state lock\n{reason}\nLock Info:\n  Path:      {path}\n  Operation: plan")
            sys.exit(1)
    time.sleep(float(os.environ.get("FAKE_PLAN_SECONDS", "0")))
    if not os.environ.get("FAKE_NO_LOCK"):
        os.rmdir(lock)
    if os.environ.get("FAKE_NEW_VERSION"):
        put(os.environ["KEY"], os.environ["FAKE_NEW_VERSION"])
    if os.environ.get("FAKE_LOCK_REMAINS"):
        put(os.environ["KEY"] + ".tflock", "")
    # Only the last plan of the lock test can ask for input.
    last = "FAKE_PLAN_EXIT" if "-input=false" in args else "FAKE_LAST_PLAN_EXIT"
    sys.exit(int(os.environ.get(last) or os.environ.get("FAKE_PLAN_EXIT", "0")))


def terraform(args):
    def state_key():
        return load(METADATA)["backend"]["config"]["key"]

    if args == ["workspace", "show"]:
        print(os.environ.get("FAKE_WORKSPACE", "default"))
    elif args[0] == "init":
        init(args)
    elif args == ["state", "pull"]:
        if os.environ.get("FAKE_PULL_FAILS"):
            sys.exit(1)
        print(os.environ.get("FAKE_PULL") or find(Key=state_key(), IsLatest=True)["body"])
    elif args == ["state", "list"]:
        # Terraform fails when the state does not exist yet.
        find(Key=state_key(), IsLatest=True)
        print("aws_s3_bucket.terraform_state")
    elif args[0] == "apply":
        log("terraform apply " + args[-1])
        put(state_key(), args[-1].removeprefix("revision="))
        put(state_key() + ".tflock", "")
        put(state_key() + ".tflock", "", marker=True)
    elif args == ["output", "-raw", "revision"]:
        print(os.environ.get("FAKE_OUTPUT") or find(Key=state_key(), IsLatest=True)["body"], end="")
    elif args[0] == "plan":
        plan(args)
    elif args[0] in ("untaint", "force-unlock") and len(args) == 2:
        log("terraform " + " ".join(args))
        if os.environ.get("FAKE_RECOVERY_FAILS"):
            sys.exit(1)
        if args[0] == "force-unlock" and not os.environ.get("FAKE_LOCK_REMAINS"):
            put(state_key() + ".tflock", "", marker=True)
    else:
        unsupported()


{"aws": aws, "terraform": terraform}[os.path.basename(sys.argv[0])](sys.argv[1:])
