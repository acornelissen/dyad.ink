/* dyad.ink device emulator */
(function () {
  var pages = [
    [
      '<div class="emu-hdr"><span>Chapter 1</span><span>p. 1</span></div>' +
      '<p class="emu-first">Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do: once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it,</p>' +
      '<p>\u201cand what is the use of a book,\u201d thought Alice \u201cwithout pictures or conversations?\u201d</p>',

      '<div class="emu-hdr"><span></span><span>p. 2</span></div>' +
      '<p>So she was considering in her own mind (as well as she could, for the hot day made her feel very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the trouble of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes ran close by her.</p>'
    ],
    [
      '<div class="emu-hdr"><span></span><span>p. 3</span></div>' +
      '<p>There was nothing so very remarkable in that; nor did Alice think it so very much out of the way to hear the Rabbit say to itself, \u201cOh dear! Oh dear! I shall be late!\u201d (when she thought it over afterwards, it occurred to her that she ought to have wondered at this,</p>',

      '<div class="emu-hdr"><span></span><span>p. 4</span></div>' +
      '<p>but at the time it all seemed quite natural); but when the Rabbit actually took a watch out of its waistcoat-pocket, and looked at it, and then hurried on, Alice started to her feet, for it flashed across her mind that she had never before seen a rabbit with either a waistcoat-pocket, or a watch to take out of it,</p>'
    ],
    [
      '<div class="emu-hdr"><span></span><span>p. 5</span></div>' +
      '<p>and burning with curiosity, she ran across the field after it, and fortunately was just in time to see it pop down a large rabbit-hole under the hedge.</p>' +
      '<p>In another moment down went Alice after it, never once considering how in the world she was to get out again.</p>',

      '<div class="emu-hdr"><span></span><span>p. 6</span></div>' +
      '<p>The rabbit-hole went straight on like a tunnel for some way, and then dipped suddenly down, so suddenly that Alice had not a moment to think about stopping herself before she found herself falling down a very deep well.</p>'
    ]
  ];

  var spread = 0;

  function el(id) { return document.getElementById(id); }

  function render() {
    var p = pages[spread];
    el('emu-a').innerHTML = p[0];
    el('emu-b').innerHTML = p[1];
  }

  function flash(panel, cb) {
    panel.classList.add('emu-flash');
    setTimeout(function () {
      panel.classList.remove('emu-flash');
      cb();
    }, 120);
  }

  function turn(dir) {
    var next = spread + dir;
    if (next < 0 || next >= pages.length) return;
    var a = el('emu-a'), b = el('emu-b');
    flash(a, function () {});
    flash(b, function () {
      spread = next;
      render();
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    render();
    var prev = document.querySelectorAll('.emu-prev');
    var next = document.querySelectorAll('.emu-next');
    for (var i = 0; i < prev.length; i++) prev[i].addEventListener('click', function () { turn(-1); });
    for (var i = 0; i < next.length; i++) next[i].addEventListener('click', function () { turn(1); });
  });
})();
