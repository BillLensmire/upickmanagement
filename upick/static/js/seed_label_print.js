document.addEventListener('DOMContentLoaded', function() {
    const selectAllCheckbox = document.getElementById('select-all');
    const seedRecordCheckboxes = document.querySelectorAll('.seed-record-checkbox');
    const printSelectedButton = document.getElementById('print-selected-labels');
    
    // Select all checkbox functionality
    selectAllCheckbox.addEventListener('change', function() {
        seedRecordCheckboxes.forEach(checkbox => {
            checkbox.checked = selectAllCheckbox.checked;
        });
        updatePrintButtonState();
    });
    
    // Individual checkbox change event
    seedRecordCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            updatePrintButtonState();
            
            // Update select all checkbox state
            const allChecked = Array.from(seedRecordCheckboxes).every(cb => cb.checked);
            const noneChecked = Array.from(seedRecordCheckboxes).every(cb => !cb.checked);
            
            selectAllCheckbox.checked = allChecked;
            selectAllCheckbox.indeterminate = !allChecked && !noneChecked;
        });
    });
    
    // Print selected labels button
    printSelectedButton.addEventListener('click', function() {
        const selectedIds = [];
        seedRecordCheckboxes.forEach(checkbox => {
            if (checkbox.checked) {
                selectedIds.push(checkbox.value);
            }
        });
        
        if (selectedIds.length > 0) {
            const url = printLabelsUrl + '?ids=' + selectedIds.join(',');
            window.open(url, '_blank');
        }
    });
    
    // Update print button state based on selections
    function updatePrintButtonState() {
        const selectedCount = Array.from(seedRecordCheckboxes).filter(cb => cb.checked).length;
        printSelectedButton.disabled = selectedCount === 0;
        
        if (selectedCount > 0) {
            printSelectedButton.innerHTML = '<i class="fas fa-print me-1"></i>Print ' + selectedCount + ' Label' + (selectedCount > 1 ? 's' : '');
        } else {
            printSelectedButton.innerHTML = '<i class="fas fa-print me-1"></i>Print Selected Labels';
        }
    }
});
