/* shared.js — injects masthead and footer into every page */

const MASTHEAD = `
<header class="cide-masthead">
  <div class="masthead-inner">
    <div class="masthead-logo-left">
      <div class="logo-badge">UPG<br>Ploiești</div>
      Petroleum-Gas<br>University of Ploiești<br>Faculty of Economic Sciences
    </div>
    <div class="masthead-center">
      <div class="cide-title">CIDE 2025</div>
      <div class="cide-subtitle">4<sup>th</sup> International Conference · Creativity and Innovation in Digital Economy</div>
    </div>
    <div class="masthead-logo-right">
      <div class="logo-badge">IDE<br>FES</div>
      Faculty of<br>Economic Sciences<br>Proceedings
    </div>
  </div>
</header>`;

const FOOTER = `
<footer class="cide-footer">
  <p><strong>Petroleum-Gas University of Ploiești Publishing House</strong></p>
  <p>39, Boulevard București, Postal code 100680 Ploiești, Romania</p>
  <p class="isbn">ISBN 978-973-719-956-0</p>
  <p style="margin-top:0.5rem">
    <a href="index.html">← Back to Proceedings</a>
  </p>
</footer>`;

document.addEventListener('DOMContentLoaded', () => {
  const mastheadEl = document.getElementById('cide-masthead');
  if (mastheadEl) mastheadEl.innerHTML = MASTHEAD;

  const footerEl = document.getElementById('cide-footer');
  if (footerEl) footerEl.innerHTML = FOOTER;
});
