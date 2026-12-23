(function () {
    const form = document.getElementById('rgz-search');
    const list = document.getElementById('rgz-list');
    const count = document.getElementById('rgz-count');

    function esc(s) {
        return String(s).replace(/[&<>"']/g, function (c) {
            return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c];
        });
    }

    function render(recipes) {
        count.textContent = 'Найдено рецептов: ' + recipes.length;

        if (!recipes.length) {
            list.innerHTML = '<p>Рецепты не найдены.</p>';
            return;
        }

        let html = '';
        for (const r of recipes) {
            const steps = r.steps.split('\n').filter(s => s.trim() !== '');
            html += '<article class="rgz-card">';
            html += '<div class="rgz-photo"><img src="' + esc(r.image) + '" alt="' + esc(r.title) + '"></div>';
            html += '<div class="rgz-card-body">';
            html += '<div class="rgz-cat">' + esc(r.category) + '</div>';
            html += '<h2>' + esc(r.title) + '</h2>';
            html += '<h3>Ингредиенты</h3><ul class="rgz-ings">';
            for (const i of r.ingredients) html += '<li>' + esc(i) + '</li>';
            html += '</ul><h3>Приготовление</h3><ol class="rgz-steps">';
            for (const s of steps) html += '<li>' + esc(s) + '</li>';
            html += '</ol>';
            if (window.RGZ_IS_ADMIN) {
                html += '<div class="rgz-actions">';
                html += '<a class="rgz-btn" href="/rgz/admin/recipe/' + r.id + '/edit">Редактировать</a> ';
                html += '<button class="rgz-btn rgz-danger rgz-delete" data-id="' + r.id +
                        '" data-title="' + esc(r.title) + '">Удалить</button>';
                html += '</div>';
            }
            html += '</div></article>';
        }
        list.innerHTML = html;
    }

    async function loadRecipes() {
        const data = new FormData(form);
        const params = new URLSearchParams();
        params.set('q', data.get('q') || '');
        params.set('ingredients', data.get('ingredients') || '');
        params.set('mode', data.get('mode') || 'all');
        const resp = await fetch('/rgz/api/recipes?' + params.toString());
        const recipes = await resp.json();
        render(recipes);
    }

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        loadRecipes();
    });

    list.addEventListener('click', async function (e) {
        if (!e.target.classList.contains('rgz-delete')) return;
        const id = e.target.dataset.id;
        if (!confirm('Удалить рецепт «' + e.target.dataset.title + '»?')) return;
        const resp = await fetch('/rgz/api/recipes/' + id, {method: 'DELETE'});
        if (resp.ok) {
            loadRecipes();
        } else {
            const err = await resp.json();
            alert(err.error || 'Ошибка удаления');
        }
    });

    loadRecipes();
})();
