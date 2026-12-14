const $ = (id) => document.getElementById(id);
const {slotLabel, formatRupees, todayISO} = window.ArenaQuote;
let selectedHour = null;
let loggedInUser = null;
let currentQuote = null;

async function api(url, options={}) {
  const response = await fetch(url, {credentials:"same-origin", ...options,
    headers: {"Content-Type":"application/json", ...(options.headers||{})}});
  let data = {};
  try { data = await response.json(); } catch (_) { data = {error:"Unexpected server response"}; }
  if (!response.ok) {
    const details = data.details ? " — " + Object.values(data.details).join(" ") : "";
    throw new Error((data.error || `Request failed (${response.status})`) + details);
  }
  return data;
}
function showMessage(text, isError=false) { $("message").textContent=text; $("message").style.color=isError?"#b45d4a":"#527d49"; }
async function loadCourts() {
  const data=await api("/api/courts");
  $("court-select").replaceChildren();
  data.courts.forEach(c=>{const o=document.createElement("option");o.value=c.id;o.textContent=`${c.name} · ₹${c.price_per_hour}/hr`; $("court-select").append(o);});
}
async function loadSlots() {
  selectedHour=null; currentQuote=null; $("book-btn").disabled=true;
  $("quote").querySelector("strong").textContent="Choose a time slot";
  $("slots").textContent="Loading…";
  try {
    const data=await api(`/api/courts/${$("court-select").value}/slots?date=${encodeURIComponent($("date-input").value)}`);
    const grid=$("slots"); grid.replaceChildren();
    data.slots.forEach(s=>{
      const b=document.createElement("button"); b.type="button"; b.className="slot "+(s.available?"available":"booked");
      b.textContent=slotLabel(s.hour); b.dataset.hour=s.hour; b.disabled=!s.available;
      b.addEventListener("click",()=>selectSlot(s.hour)); grid.append(b);
    });
  } catch(e) { $("slots").textContent=e.message; }
}
async function selectSlot(hour) {
  selectedHour=hour; document.querySelectorAll(".slot").forEach(b=>b.classList.toggle("selected",Number(b.dataset.hour)===hour));
  await loadQuote();
}
async function loadQuote() {
  try {
    const params=new URLSearchParams({court_id:$("court-select").value,date:$("date-input").value,start_hour:selectedHour,hours:$("hours-select").value});
    currentQuote=await api(`/api/quote?${params}`);
    $("quote").querySelector("strong").textContent=formatRupees(currentQuote.total);
    $("quote").querySelector(".quote-note").textContent=`Subtotal ${formatRupees(currentQuote.subtotal)} · GST ${formatRupees(currentQuote.gst)}`;
    $("book-btn").disabled=!loggedInUser;
  } catch(e) { showMessage(e.message,true); }
}
async function loadBookings() {
  if(!loggedInUser){$("my-bookings").innerHTML='<li class="empty-state">Sign in to see your bookings.</li>';$("booking-count").textContent="—";return;}
  const data=await api("/api/bookings/mine"); const list=$("my-bookings"); list.replaceChildren(); $("booking-count").textContent=String(data.count).padStart(2,"0");
  if(!data.bookings.length){const li=document.createElement("li");li.className="empty-state";li.textContent="No bookings yet. Your next game starts here.";list.append(li);return;}
  data.bookings.forEach(b=>{
    const li=document.createElement("li"); li.dataset.id=b.id;
    const main=document.createElement("div");main.className="booking-main";
    const title=document.createElement("strong");title.textContent=b.court_name;
    const detail=document.createElement("span");detail.textContent=`${b.play_date} · ${slotLabel(b.start_hour)} · ${b.hours} hr · ${formatRupees(b.amount)}`;
    const status=document.createElement("div");status.className="booking-status";status.textContent=b.status;
    main.append(title,detail,status);li.append(main);
    if(b.status==="booked"){const cancel=document.createElement("button");cancel.className="cancel-btn";cancel.textContent="Cancel";cancel.addEventListener("click",async()=>{try{await api(`/api/bookings/${b.id}/cancel`,{method:"POST"});await loadBookings();await loadSlots();showMessage("Booking cancelled.");}catch(e){showMessage(e.message,true);}});li.append(cancel);}
    list.append(li);
  });
}
function setUser(user) {
  loggedInUser=user; $("auth-area").classList.toggle("hidden",!!user); $("logout-btn").classList.toggle("hidden",!user);
  $("user-info").textContent=user?`Logged in as ${user.name} · ${user.role}`:"Sign in to manage your bookings.";
  $("book-btn").disabled=!(user&&selectedHour!==null&&currentQuote);
  loadBookings();
}
$("login-form").addEventListener("submit",async e=>{e.preventDefault();try{const d=await api("/api/auth/login",{method:"POST",body:JSON.stringify({email:$("login-email").value,password:$("login-password").value})});setUser(d.user);showMessage("Welcome back!");}catch(err){showMessage(err.message,true);}});
$("register-form").addEventListener("submit",async e=>{e.preventDefault();try{const d=await api("/api/auth/register",{method:"POST",body:JSON.stringify({name:$("reg-name").value,email:$("reg-email").value,password:$("reg-password").value})});setUser(d.user);showMessage("Account created. You're all set!");}catch(err){showMessage(err.message,true);}});
$("logout-btn").addEventListener("click",async()=>{try{await api("/api/auth/logout",{method:"POST"});setUser(null);showMessage("You have logged out.");}catch(e){showMessage(e.message,true);}});
$("court-select").addEventListener("change",loadSlots);$("date-input").addEventListener("change",loadSlots);
$("hours-select").addEventListener("change",()=>{if(selectedHour!==null)loadQuote();});
$("book-btn").addEventListener("click",async()=>{if(!loggedInUser||selectedHour===null)return;try{const b=await api("/api/bookings",{method:"POST",body:JSON.stringify({court_id:Number($("court-select").value),date:$("date-input").value,start_hour:selectedHour,hours:Number($("hours-select").value)})});showMessage(`Booked! Booking #${b.id} – ${formatRupees(b.amount)}`);await loadSlots();await loadBookings();}catch(e){showMessage(e.message,true);}});
(async()=>{ $("date-input").value=todayISO();try{await loadCourts();await loadSlots();const me=await api("/api/auth/me");setUser(me.user);}catch(e){if(e.message!=="Login required")showMessage("Could not reach the server: "+e.message,true);}})();
