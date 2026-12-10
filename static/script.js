const form = document.getElementById("bookingForm");
const errorMessage = document.getElementById("errorMessage");
const result = document.getElementById("result");

form.addEventListener("submit", function (event) {

    errorMessage.textContent = "";
    result.textContent = "";

    const hotel = document.getElementById("hotel").value;
    const leadTime = document.getElementById("leadTime").value;
    const weekNights = document.getElementById("weekNights").value;
    const weekendNights = document.getElementById("weekendNights").value;
    const previousCancellations = document.getElementById("previousCancellations").value;
    const specialRequests = document.getElementById("specialRequests").value;

    if (
        hotel === "" ||
        leadTime === "" ||
        weekNights === "" ||
        weekendNights === "" ||
        previousCancellations === "" ||
        specialRequests === ""
    ) {
        event.preventDefault();
        errorMessage.textContent = "Please complete all fields.";
        return;
    }

    const values = [
        leadTime,
        weekNights,
        weekendNights,
        previousCancellations,
        specialRequests
    ];

    for (let value of values) {
        if (value < 0 || !Number.isInteger(Number(value))) {
            event.preventDefault();
            errorMessage.textContent =
                "Only non-negative whole numbers are allowed.";
            return;
        }
    }
});