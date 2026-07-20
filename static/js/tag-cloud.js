document.addEventListener('DOMContentLoaded', function () {
  const tagRow = document.getElementById('tagRow');
  if (!tagRow) return;
  const container = tagRow.parentElement;
  const left = container.querySelector('.tag-arrow.left');
  const right = container.querySelector('.tag-arrow.right');

  function updateArrows() {
    // show arrows if overflow
    const isOverflowing = tagRow.scrollWidth > tagRow.clientWidth + 1;
    if (isOverflowing) {
      left.classList.add('show');
      right.classList.add('show');
    } else {
      left.classList.remove('show');
      right.classList.remove('show');
    }

    // hide left when at start, hide right when at end
    if (tagRow.scrollLeft <= 0) {
      left.style.opacity = '0.4';
      left.disabled = true;
    } else {
      left.style.opacity = '1';
      left.disabled = false;
    }
    if (tagRow.scrollLeft + tagRow.clientWidth >= tagRow.scrollWidth - 1) {
      right.style.opacity = '0.4';
      right.disabled = true;
    } else {
      right.style.opacity = '1';
      right.disabled = false;
    }
  }

  // Scroll by N tags width (approx)
  function scrollByTags(n) {
    const tag = tagRow.querySelector('.tag');
    if (!tag) return;
    const style = window.getComputedStyle(tag);
    const gap = parseFloat(getComputedStyle(tagRow).gap) || 12;
    const tagWidth = tag.getBoundingClientRect().width + gap;
    tagRow.scrollBy({ left: n * tagWidth, behavior: 'smooth' });
  }

  // Scroll 1 tag per click (finer control)
  left.addEventListener('click', () => scrollByTags(-1));
  right.addEventListener('click', () => scrollByTags(1));

  // Debounced scroll handler: update arrows while scrolling and snap when scrolling stops
  let scrollDebounce = null;
  tagRow.addEventListener('scroll', () => {
    window.requestAnimationFrame(updateArrows);
    clearTimeout(scrollDebounce);
    scrollDebounce = setTimeout(() => {
      snapToNearestTag();
    }, 120);
  });

  let resTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(resTimer);
    resTimer = setTimeout(updateArrows, 120);
  });

  // Initial update after fonts load
  setTimeout(updateArrows, 50);

  // Optional: support keyboard arrows when container focused
  container.tabIndex = -1;
  container.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      scrollByTags(-1);
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      scrollByTags(1);
    }
  });

  // Snap logic: find closest .tag element to center and smooth-scroll it to center
  function snapToNearestTag() {
    const tags = Array.from(tagRow.querySelectorAll('.tag'));
    if (tags.length === 0) return;
    const rowCenter = tagRow.scrollLeft + tagRow.clientWidth / 2;
    let nearest = null;
    let nearestDist = Infinity;
    for (const tag of tags) {
      const tagLeft = tag.offsetLeft;
      const tagCenter = tagLeft + tag.getBoundingClientRect().width / 2;
      const dist = Math.abs(tagCenter - rowCenter);
      if (dist < nearestDist) {
        nearestDist = dist;
        nearest = tag;
      }
    }
    if (nearest) {
      const targetCenter = nearest.offsetLeft + nearest.getBoundingClientRect().width / 2;
      const scrollTo = targetCenter - tagRow.clientWidth / 2;
      tagRow.scrollTo({ left: scrollTo, behavior: 'smooth' });
    }
  }
});