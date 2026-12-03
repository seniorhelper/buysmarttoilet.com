/* Variant picker: updates price, SKU and the buy/call buttons for the chosen option. */
(function () {
  var radios = document.querySelectorAll('.vpick input[type="radio"]');
  if (!radios.length) { return; }
  var price = document.getElementById("price"), sku = document.getElementById("sku");
  var buy = document.getElementById("buy"), call = document.getElementById("call");
  function pick(r) {
    price.textContent = r.getAttribute("data-price");
    sku.textContent = r.value;
    var link = r.getAttribute("data-link");
    if (link && /^https:\/\/buy\.stripe\.com\//.test(link)) {
      buy.href = link; buy.hidden = false; call.hidden = true;
    } else {
      buy.removeAttribute("href"); buy.hidden = true; call.hidden = false;
    }
  }
  Array.prototype.forEach.call(radios, function (r) {
    r.addEventListener("change", function () { if (r.checked) { pick(r); } });
  });
})();
