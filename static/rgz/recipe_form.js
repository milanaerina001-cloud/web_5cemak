(function () {
    const form = document.getElementById('recipe-form');
    const errorBox = document.getElementById('rgz-form-error');
    const id = window.RGZ_RECIPE_ID;

    form.addEventListener('submit', async function (e) {
        e.preventDefault();
        errorBox.textContent = '';

        const fd = new FormData(form);
        const payload = {
            title: fd.get('title'),
            category: fd.get('category'),
            ingredients: String(fd.get('ingredients') || '').split(',')
                .map(s => s.trim()).filter(s => s),
            steps: fd.get('steps'),
            image: fd.get('image')
        };

        const url = id ? '/rgz/api/recipes/' + id : '/rgz/api/recipes';
        const method = id ? 'PUT' : 'POST';

        const resp = await fetch(url, {
            method: method,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });

        if (resp.ok) {
            window.location.href = '/rgz/';
        } else {
            const err = await resp.json();
            errorBox.textContent = err.error || 'Ошибка сохранения';
        }
    });
})();
