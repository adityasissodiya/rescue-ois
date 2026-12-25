#!/usr/bin/env python3
"""Builds the two jars from the released sources. You need this only if you change a test program.

    git clone --depth 1 --branch 0.13.0  https://github.com/eclipse-tractusx/tractusx-edc  tx-0.13.0
    git clone --depth 1 --branch v0.17.0 https://github.com/eclipse-edc/Connector          edc-0.17.0
    python3 build.py 0.13.0 tx-0.13.0 edc-0.17.0

For the older release line: tags 0.12.4 and v0.15.1, then: python3 build.py 0.12.4 tx-0.12.4 edc-0.15.1
Needs a Java 17 (or newer) JDK. No other library is downloaded: src/stand-ins has empty copies of annotations and of a
few interfaces that the released sources mention but that play no part in the tests.
"""
import os, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
CONNECTOR = ["core/core-utils", "edc-extensions/bpn-validation/bpn-validation-spi", "edc-extensions/cx-policy", "spi/bdrs-client-spi", "spi/core-spi"]
ENGINE = ["core/common/lib/policy-engine-lib", "core/common/lib/policy-evaluator-lib", "spi/common/boot-spi", "spi/common/connector-participant-context-spi",
          "spi/common/core-spi", "spi/common/json-ld-spi", "spi/common/participant-context-config-spi", "spi/common/participant-context-single-spi",
          "spi/common/participant-spi", "spi/common/policy/request-policy-context-spi", "spi/common/policy-engine-spi", "spi/common/policy-model",
          "spi/common/transform-spi", "spi/common/validator-spi", "spi/common/verifiable-credentials-spi", "spi/control-plane/asset-spi",
          "spi/control-plane/catalog-spi", "spi/control-plane/contract-spi", "spi/control-plane/control-plane-spi", "spi/control-plane/policy-spi",
          "spi/control-plane/transfer-spi", "spi/policy-monitor/policy-monitor-spi"]

def main(release, connector, engine):
    folders = [HERE / "src/stand-ins"] + [pathlib.Path(connector) / m / "src/main/java" for m in CONNECTOR] + [pathlib.Path(engine) / m / "src/main/java" for m in ENGINE]
    missing = [str(f) for f in folders if not f.is_dir()]
    if missing: sys.exit("not found, is this the right tag?\n  " + "\n  ".join(missing))
    with tempfile.TemporaryDirectory() as out:
        subprocess.run(["javac", "--release", "17", "-proc:none", "-nowarn", "-implicit:class", "-encoding", "UTF-8", "-sourcepath", os.pathsep.join(map(str, folders)),
                        "-d", out, *map(str, sorted((HERE / "src").glob("*.java")))], check=True)
        shutil.copytree(HERE / "licences", pathlib.Path(out) / "META-INF/licences")
        jar = HERE / f"engine-{release}.jar"
        subprocess.run(["jar", "--create", "--no-manifest", "--file", str(jar), "-C", out, "."], check=True)
    print("written:", jar.name)

if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*sys.argv[1:])
