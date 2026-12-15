/* Searchable, sortable table for the AdSense database pages.
   <div class="adb" data-src="/data/x.json" data-cols='[["key","Label"],...]'></div> */
(function () {
  var PER = 100;
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function init(box) {
    var cols = JSON.parse(box.getAttribute("data-cols"));
    var rows = [], view = [], page = 0, sortKey = null, sortDir = 1;
    box.innerHTML =
      '<div class="adb-bar"><input type="search" class="adb-q" placeholder="Search..." aria-label="Search this database">' +
      '<span class="adb-count"></span></div>' +
      '<div class="adb-wrap"><table class="adb-t"><thead><tr>' +
      cols.map(function (c) { return '<th data-k="' + c[0] + '" tabindex="0">' + esc(c[1]) + "</th>"; }).join("") +
      "</tr></thead><tbody></tbody></table></div>" +
      '<div class="adb-pager"><button type="button" class="adb-prev">Previous</button> <span class="adb-page"></span> <button type="button" class="adb-next">Next</button></div>';
    var q = box.querySelector(".adb-q"), tb = box.querySelector("tbody");
    function apply() {
      var t = q.value.trim().toLowerCase();
      view = !t ? rows.slice() : rows.filter(function (r) {
        return cols.some(function (c) { return String(r[c[0]] || "").toLowerCase().indexOf(t) >= 0; });
      });
      if (sortKey) view.sort(function (a, b) {
        return String(a[sortKey] || "").localeCompare(String(b[sortKey] || ""), undefined, { numeric: true }) * sortDir;
      });
      page = 0; draw();
    }
    function draw() {
      var pages = Math.max(1, Math.ceil(view.length / PER));
      if (page >= pages) page = pages - 1;
      var part = view.slice(page * PER, page * PER + PER);
      tb.innerHTML = part.map(function (r) {
        return "<tr>" + cols.map(function (c) { return '<td data-l="' + esc(c[1]) + '">' + esc(r[c[0]]) + "</td>"; }).join("") + "</tr>";
      }).join("");
      box.querySelector(".adb-count").textContent = view.length.toLocaleString() + " of " + rows.length.toLocaleString() + " entries";
      box.querySelector(".adb-page").textContent = "Page " + (page + 1) + " of " + pages;
      box.querySelector(".adb-prev").disabled = page === 0;
      box.querySelector(".adb-next").disabled = page >= pages - 1;
    }
    q.addEventListener("input", apply);
    box.querySelector(".adb-prev").onclick = function () { page--; draw(); box.scrollIntoView(); };
    box.querySelector(".adb-next").onclick = function () { page++; draw(); box.scrollIntoView(); };
    box.querySelectorAll("th").forEach(function (th) {
      function go() {
        var k = th.getAttribute("data-k");
        sortDir = sortKey === k ? -sortDir : 1; sortKey = k;
        box.querySelectorAll("th").forEach(function (x) { x.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", sortDir > 0 ? "ascending" : "descending");
        apply();
      }
      th.onclick = go;
      th.onkeydown = function (e) { if (e.key === "Enter") go(); };
    });
    fetch(box.getAttribute("data-src")).then(function (r) { return r.json(); }).then(function (d) { rows = d; apply(); });
  }
  document.querySelectorAll(".adb").forEach(init);
})();
