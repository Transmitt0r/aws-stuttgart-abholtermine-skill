// Paste this async-function body into the routine's Script field.
const repoPath = args?.repo_path;
const urlFile = args?.url_file;
if (typeof repoPath !== "string" || !repoPath.startsWith("/")) {
  throw new Error("Set script_args.repo_path to the installed repository directory.");
}
if (typeof urlFile !== "string" || !urlFile.startsWith("/")) {
  throw new Error("Set script_args.url_file to the private calendar URL file.");
}

const quoteShell = (value) => `'${value.replace(/'/g, "'\\''")}'`;
let result;
try {
  result = await tools.shell(
    `.venv/bin/python gelber-sack-pickup/scripts/check_pickup.py --url-file ${quoteShell(urlFile)}`,
    { cwd: repoPath },
  );
} catch {
  throw new Error("Gelber-Sack-Checker konnte nicht erfolgreich ausgeführt werden.");
}
if (!result || result.ok !== true) {
  throw new Error("Gelber-Sack-Checker konnte nicht erfolgreich ausgeführt werden.");
}

const output = typeof result.output === "string" ? result.output.trim() : "";
if (output === "") return;

let event;
try {
  event = JSON.parse(output);
} catch {
  throw new Error("Gelber-Sack-Checker lieferte kein gültiges JSON.");
}
const keys = event && typeof event === "object" && !Array.isArray(event)
  ? Object.keys(event).sort().join(",")
  : "";
const isoDate = typeof event?.pickup_date === "string"
  && /^\d{4}-\d{2}-\d{2}$/.test(event.pickup_date)
  && !Number.isNaN(Date.parse(`${event.pickup_date}T00:00:00.000Z`))
  && new Date(`${event.pickup_date}T00:00:00.000Z`).toISOString().slice(0, 10) === event.pickup_date;

const berlinParts = new Intl.DateTimeFormat("en-CA", {
  timeZone: "Europe/Berlin",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
}).formatToParts(new Date(now));
const datePart = Object.fromEntries(berlinParts.map(({ type, value }) => [type, value]));
const expectedDate = new Date(Date.UTC(
  Number(datePart.year), Number(datePart.month) - 1, Number(datePart.day) + 1,
)).toISOString().slice(0, 10);

if (keys !== "pickup_date,waste_type" || !isoDate
    || event.pickup_date !== expectedDate || event.waste_type !== "Gelber Sack") {
  throw new Error("Gelber-Sack-Checker lieferte unpassende oder ungültige Termindaten.");
}

// The routine's fixed reminder instructions live in its Instructions field.
// This prompt contains only the validated event facts from the checker.
return { send: { prompt: JSON.stringify({
  pickup_date: event.pickup_date,
  waste_type: event.waste_type,
}) } };
