(function (global) {
  function slotLabel(hour) {
    const suffix = hour >= 12 ? "PM" : "AM";
    const display = hour % 12 || 12;
    return `${display} ${suffix}`;
  }
  function formatRupees(value) {
    const amount = Number(value);
    return `₹${amount.toLocaleString("en-IN")}`;
  }
  function todayISO() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  }
  global.ArenaQuote = { slotLabel, formatRupees, todayISO };
})(window);
