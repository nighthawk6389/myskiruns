/** The calendar day where the skier is, as a trip stores it (YYYY-MM-DD).
 * Not toISOString(): that is the day in Greenwich, already tomorrow on an
 * evening in the Rockies. */
export function dayOf(d: Date): string {
  const two = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`;
}
