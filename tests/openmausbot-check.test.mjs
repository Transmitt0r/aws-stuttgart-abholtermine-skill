import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const source = await readFile(new URL("../gelber-sack-pickup/scripts/openmausbot-check.js", import.meta.url), "utf8");
const expectedNow = Date.parse("2027-01-01T12:00:00+01:00");
const validOutput = '{"pickup_date":"2027-01-02","waste_type":"Gelber Sack"}';

async function runScript({ ok = true, output = "", now = expectedNow } = {}) {
  let command;
  let options;
  const tools = {
    shell: async (receivedCommand, receivedOptions) => {
      command = receivedCommand;
      options = receivedOptions;
      if (output === "__throw__") throw new Error("private shell diagnostic");
      return { ok, output };
    },
  };
  const execute = new Function(
    "tools", "args", "now",
    `return (async () => {\n${source}\n})();`,
  );
  const result = await execute(tools, {
    repo_path: "/opt/gelber-sack repo",
    url_file: "/home/test/calendar file.txt",
  }, now);
  return { result, command, options };
}

test("valid hit wakes with only the validated event facts", async () => {
  const { result, command, options } = await runScript({ output: validOutput });
  assert.deepEqual(result, {
    send: { prompt: '{"pickup_date":"2027-01-02","waste_type":"Gelber Sack"}' },
  });
  assert.match(command, /^\.venv\/bin\/python /);
  assert.match(command, /scripts\/check_pickup\.py/);
  assert.match(command, /'\/home\/test\/calendar file\.txt'/);
  assert.equal(options.cwd, "/opt/gelber-sack repo");
});

test("successful empty stdout stays quiet", async () => {
  const { result } = await runScript({ output: "  \n" });
  assert.equal(result, undefined);
});

test("shell failure stops without sending", async () => {
  await assert.rejects(runScript({ ok: false, output: "private diagnostic" }), /nicht erfolgreich/);
  await assert.rejects(runScript({ output: "__throw__" }), (error) => {
    assert.match(error.message, /nicht erfolgreich/);
    assert.doesNotMatch(error.message, /private shell diagnostic/);
    return true;
  });
});

test("invalid JSON stops without sending", async () => {
  await assert.rejects(runScript({ output: "{not-json" }), /kein gültiges JSON/);
});

test("unexpected facts or date stop without sending", async () => {
  await assert.rejects(runScript({ output: '{"pickup_date":"2027-01-02","waste_type":"Gelber Sack","address":"secret"}' }), /ungültige Termindaten/);
  await assert.rejects(runScript({ output: '{"pickup_date":"2027-01-03","waste_type":"Gelber Sack"}' }), /ungültige Termindaten/);
});
