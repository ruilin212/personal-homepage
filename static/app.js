// Terry 个人主页前端：主题切换、从 API 加载项目和笔记、访问量、留言表单。
(function () {
  // ---- 深色 / 浅色主题（保存在 localStorage） ----
  var root = document.documentElement;
  var saved = localStorage.getItem("theme");
  var toggle = document.getElementById("themeToggle");
  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    toggle.textContent = theme === "dark" ? "☀️ 浅色" : "🌙 深色";
    localStorage.setItem("theme", theme);
  }
  applyTheme(saved === "dark" || saved === "light" ? saved : "light");
  toggle.addEventListener("click", function () {
    applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
  });

  // ---- 访问量：记录一次，显示总数 ----
  fetch("/api/visits", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: "/" }) })
    .then(function (r) { return r.json(); })
    .then(function (d) { document.getElementById("visitCount").textContent = d.visits; })
    .catch(function () { document.getElementById("visitCount").textContent = "—"; });

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // ---- 项目：从 /api/projects 加载 ----
  fetch("/api/projects")
    .then(function (r) { return r.json(); })
    .then(function (projects) {
      var el = document.getElementById("projectList");
      el.innerHTML = projects.map(function (p) {
        return '<div class="card"><h3><a href="' + esc(p.url) + '">' + esc(p.title) + "</a></h3><p>" + esc(p.description) + "</p>" +
          p.tags.map(function (t) { return '<span class="tag">' + esc(t) + "</span>"; }).join("") + "</div>";
      }).join("");
    })
    .catch(function () {
      document.getElementById("projectList").innerHTML = '<p class="coming">项目加载失败，请刷新重试。</p>';
    });

  // ---- 笔记：从 /api/posts 加载 ----
  fetch("/api/posts")
    .then(function (r) { return r.json(); })
    .then(function (posts) {
      var el = document.getElementById("postList");
      el.innerHTML = posts.map(function (p) {
        return '<article class="card"><h3>' + esc(p.title) + '</h3><p class="date">' + esc(p.created_at) + "</p><p>" +
          esc(p.body).replace(/\n/g, "<br>") + "</p></article>";
      }).join("");
    })
    .catch(function () {
      document.getElementById("postList").innerHTML = '<p class="coming">笔记加载失败，请刷新重试。</p>';
    });

  // ---- 留言表单：POST /api/contact ----
  var form = document.getElementById("contactForm");
  var status = document.getElementById("contactStatus");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    status.className = "status";
    status.textContent = "发送中…";
    fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: document.getElementById("cName").value.trim(),
        email: document.getElementById("cEmail").value.trim(),
        message: document.getElementById("cMessage").value.trim()
      })
    })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        if (res.ok) {
          status.className = "status ok";
          status.textContent = "留言已发送，谢谢！";
          form.reset();
        } else {
          status.className = "status err";
          status.textContent = res.d.error || "发送失败，请重试。";
        }
      })
      .catch(function () {
        status.className = "status err";
        status.textContent = "网络错误，请重试。";
      })
      .finally(function () { btn.disabled = false; });
  });
})();
