function add_class(element, class_name) {
    remove_class(element, class_name);
    element.classList = element.classList.toString().trim() + " " + class_name;
}

function remove_class(element, class_name) {
    element.classList = element.classList.toString().replace(class_name, "");
}

function show(element) {
    remove_class(element, "hidden")
}

function hide(element) {
    add_class(element, "hidden")
}

function loader() {
    return document.querySelector("#loader");
}

function navigate(element) {
    window.location.hash = "#" + element;
}

function navigate_to(element) {
    var new_page = document.querySelector(element);

    buttons = document.querySelectorAll("#menu button");

    buttons.forEach(button => {
        remove_class(button, "active")
    });

    new_page_button = document.querySelector("#menu button[dst=" + new_page.id + "]");
    add_class(new_page_button, "active");

    pages = document.querySelectorAll(".page");

    pages.forEach(page => {
        hide(page);
    });

    show(new_page);
}

function configure_navigation() {
    window.addEventListener("hashchange", function() {
        navigate_to(window.location.hash);
    });
}

function configure_menu_buttons() {
    var buttons = document.querySelectorAll("#menu button");
    buttons.forEach(button =>{
        button.addEventListener("click", function() {
            window.location.hash = button.attributes.getNamedItem("dst").value;
        });
    });
}

function set_relay(relay, state) {
    var request = new Request("/relay/" + relay + "/" + state);
    fetch(request).then(response => {
        if (response.ok) {
            get_relays();
        }
        else {
            console.error(response.statusText);
        }
    });
}

function set_relays(state) {
    var request = new Request("/relays/" + state);
    fetch(request).then(response => {
        if (response.ok) {
            get_relays();
        }
        else {
            console.error(response.statusText);
        }
    });
}

function get_relays() {
    show(loader());
    var request = new Request("/relays");
    fetch(request).then((response) => {       
        response.json().then(relays => {
            var container = document.querySelector("#relays .container");
            container.innerHTML = "";
            var table = document.createElement("table");
            table.class_name = "relays";
            
            var row = table.insertRow();
            var name = row.insertCell();
            name.innerText = "All";
            var toggles = row.insertCell();
            toggles.innerHTML =
                "<button onclick=\"set_relays(0)\"><i class=\"fa-solid fa-toggle-off\"></i></button>" +
                "<button onclick=\"set_relays(1)\"><i class=\"fa-solid fa-toggle-on\"></i></button>";

            relay_index = 0;
            relays.forEach(relay => {
                var row = table.insertRow();
                var name = row.insertCell();
                name.innerText = "Relay #" + ++relay_index;
                var toggle = row.insertCell();
                toggle.innerHTML = "<button onclick=\"set_relay(" + relay_index + ", " + (relay ? 0 : 1) + ")\"><i class=\"fa-solid fa-toggle-" + (relay ? "on" : "off") + "\"></i></button>"
            });

            container.appendChild(table);
            hide(loader());
        });
    });
}

function toggle_static() {
    var toggle = document.querySelector("input[name=wifi_ip_mode]:checked").value == "dhcp";
    var elements = document.querySelectorAll(".static_ip");
    elements.forEach(element => {
        if (toggle) {
            hide(element);
        }
        else {
            show(element);
        }
    });
}

function load_config() {
    show(loader());
    var request = new Request("/config");
    fetch(request).then((response) => {       
        response.json().then(config => {
            var relay_sizes = document.querySelectorAll("#relay_size option");
            relay_sizes.forEach(relay_size => {
                relay_size.removeAttribute("selected");
            });
            document.querySelector("#relay_size option[value='" + config.relay_size + "']").setAttribute("selected", "selected");

            var relay_addresses = document.querySelectorAll("#relay_address option");
            relay_addresses.forEach(relay_address => {
                relay_address.removeAttribute("selected");
            });
            document.querySelector("#relay_address option[value='" + config.relay_address + "']").setAttribute("selected", "selected");

            var relay_scls = document.querySelectorAll("#relay_scl option");
            relay_scls.forEach(relay_scl => {
                relay_scl.removeAttribute("selected");
            });
            document.querySelector("#relay_scl option[value='" + config.relay_scl + "']").setAttribute("selected", "selected");

            var relay_sdas = document.querySelectorAll("#relay_sda option");
            relay_sdas.forEach(relay_sda => {
                relay_sda.removeAttribute("selected");
            });
            document.querySelector("#relay_sda option[value='" + config.relay_sda + "']").setAttribute("selected", "selected");

            document.querySelector("#wifi_mode_ap").removeAttribute("checked");
            document.querySelector("#wifi_mode_station").removeAttribute("checked");

            if (config.wifi_mode == "ap") {            
                document.querySelector("#wifi_mode_ap").setAttribute("checked", "checked");
            }

            if (config.wifi_mode == "station") {            
                document.querySelector("#wifi_mode_station").setAttribute("checked", "checked");
            }

            document.querySelector("#wifi_ssid").value = config.wifi_ssid;
            document.querySelector("#wifi_password").value = config.wifi_password;

            document.querySelector("#wifi_ip_mode_dhcp").removeAttribute("checked");
            document.querySelector("#wifi_ip_mode_static").removeAttribute("checked");

            if (config.wifi_ip_mode == "dhcp") {
                document.querySelector("#wifi_ip_mode_dhcp").setAttribute("checked", "checked");
            }

            if (config.wifi_ip_mode == "static") {
                document.querySelector("#wifi_ip_mode_static").setAttribute("checked", "checked");
            }

            document.querySelector("#wifi_ip_address").value = config.wifi_ip_address;
            document.querySelector("#wifi_ip_subnet").value = config.wifi_ip_subnet;
            document.querySelector("#wifi_ip_gateway").value = config.wifi_ip_gateway;
            document.querySelector("#wifi_ip_dns").value = config.wifi_ip_dns;
            toggle_static();
            hide(loader());
        });
    });
}

function save_config() {
    show(loader());
    var new_config = {};
    new_config.relay_size = document.querySelector("#relay_size").value;
    new_config.relay_address = document.querySelector("#relay_address").value;
    new_config.relay_scl = document.querySelector("#relay_scl").value;
    new_config.relay_sda = document.querySelector("#relay_sda").value;
    new_config.wifi_mode = document.querySelector("input[name=wifi_mode]:checked").value;
    new_config.wifi_ssid = document.querySelector("#wifi_ssid").value;
    new_config.wifi_password = document.querySelector("#wifi_password").value;
    new_config.wifi_ip_mode = document.querySelector("input[name=wifi_ip_mode]:checked").value;
    new_config.wifi_ip_address = document.querySelector("#wifi_ip_address").value;
    new_config.wifi_ip_subnet = document.querySelector("#wifi_ip_subnet").value;
    new_config.wifi_ip_gateway = document.querySelector("#wifi_ip_gateway").value;
    new_config.wifi_ip_dns = document.querySelector("#wifi_ip_dns").value;
    
    var request = new Request("/config", {
        method: "POST",
        headers: {
            "Accept":"application/json",
            "Content-type":"application/json",
        },
        body: JSON.stringify(new_config)
    });
    fetch(request).then((response) => {
        if(response.ok) {
            response.json().then(status =>{
                if(status.success) {
                    alert("Success! Please Reboot to apply changes!");
                }
                else {
                    alert("Failed!\n" + status.errors.join("\n"));
                }
            });
        }
    });
    hide(loader());
}

function reboot() {
    var request = new Request("/reset");
    try {
        fetch(request);
    }
    finally{
        show(loader());
        alert("Retrying to connect after 20 seconds.");
        setTimeout(function(){
            document.location.reload();
        }, 20000);
    }
}

window.addEventListener("load", function () {
    configure_navigation();
    configure_menu_buttons();
    load_config();
    navigate_to(window.location.hash.length == 0 ? "#main" : window.location.hash);
    get_relays();
    hide(loader());
});