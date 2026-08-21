export function calculateRemainingTime(target, now = new Date()) {
  const difference = new Date(target).getTime() - now.getTime();
  const totalSeconds = Math.max(0, Math.floor(difference / 1000));
  return {
    expired: difference <= 0,
    days: Math.floor(totalSeconds / 86400),
    hours: Math.floor((totalSeconds % 86400) / 3600),
    minutes: Math.floor((totalSeconds % 3600) / 60),
    seconds: totalSeconds % 60,
  };
}

export function calculateAge(birthDate, now = new Date()) {
  const birth = new Date(`${birthDate}T00:00:00`);
  let years = now.getFullYear() - birth.getFullYear();
  const anniversary = new Date(now.getFullYear(), birth.getMonth(), birth.getDate());
  if (now < anniversary) years -= 1;
  const lastBirthday = new Date(now.getFullYear() - (now < anniversary ? 1 : 0), birth.getMonth(), birth.getDate());
  const elapsed = now - lastBirthday;
  return {
    years,
    days: Math.floor(elapsed / 86400000),
    hours: now.getHours(),
    minutes: now.getMinutes(),
    seconds: now.getSeconds(),
  };
}
