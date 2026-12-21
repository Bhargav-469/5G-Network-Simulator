// ============================================
// 5G Network Slice Isolation Attack Simulator
// Live Dashboard
// ============================================

// ---------- Utility ----------

function createLineChart(id, title, minY = 0, maxY = 100) {

    const ctx = document.getElementById(id);

    return new Chart(ctx, {

        type: "line",

        data: {

            labels: [],

            datasets: [

                {
                    label: "eMBB",
                    data: [],
                    borderColor: "#007bff",
                    fill: false,
                    tension: 0.3
                },

                {
                    label: "URLLC",
                    data: [],
                    borderColor: "#28a745",
                    fill: false,
                    tension: 0.3
                },

                {
                    label: "IoT",
                    data: [],
                    borderColor: "#dc3545",
                    fill: false,
                    tension: 0.3
                }

            ]

        },

        options: {

            responsive: true,

            animation: false,

            plugins: {

                title: {

                    display: true,

                    text: title

                }

            },

            scales: {

                y: {

                    min: minY,

                    max: maxY

                }

            }

        }

    });

}

// ------------------------------------
// Charts
// ------------------------------------

const cpuChart = new Chart(

    document.getElementById("cpuChart"),

    {

        type: "line",

        data: {

            labels: [],

            datasets: [

                {

                    label: "CPU %",

                    data: [],

                    borderColor: "#ff8800",

                    fill: false,

                    tension: 0.3

                }

            ]

        },

        options: {

            responsive: true,

            animation: false,

            scales: {

                y: {

                    min: 0,

                    max: 100

                }

            }

        }

    }

);

const latencyChart =
createLineChart("latencyChart","Latency",0,120);

const throughputChart =
createLineChart("throughputChart","Throughput",0,150);

const packetChart =
createLineChart("packetLossChart","Packet Loss",0,100);

const jitterChart =
createLineChart("jitterChart","Jitter",0,60);

const healthChart =
createLineChart("healthChart","Health",0,100);

// ------------------------------------
// Helper
// ------------------------------------

function push(chart,value1,value2,value3){

    const now=new Date();

    const label=

    now.getHours()+":"+

    now.getMinutes()+":"+

    now.getSeconds();

    chart.data.labels.push(label);

    chart.data.datasets[0].data.push(value1);

    chart.data.datasets[1].data.push(value2);

    chart.data.datasets[2].data.push(value3);

    if(chart.data.labels.length>20){

        chart.data.labels.shift();

        chart.data.datasets.forEach(ds=>ds.data.shift());

    }

    chart.update();

}

function pushCPU(value){

    const now=new Date();

    const label=

    now.getHours()+":"+

    now.getMinutes()+":"+

    now.getSeconds();

    cpuChart.data.labels.push(label);

    cpuChart.data.datasets[0].data.push(value);

    if(cpuChart.data.labels.length>20){

        cpuChart.data.labels.shift();

        cpuChart.data.datasets[0].data.shift();

    }

    cpuChart.update();

}

// ------------------------------------
// Dashboard Update
// ------------------------------------

async function updateDashboard(){

    const response=await fetch("/metrics");

    const data=await response.json();

    // --------------------------
    // System Monitoring
    // --------------------------

    document.getElementById("cpu").innerHTML=data.cpu.toFixed(1);

    document.getElementById("memory").innerHTML=data.memory.toFixed(1);

    document.getElementById("sent").innerHTML=data.sent;

    document.getElementById("recv").innerHTML=data.recv;

    // --------------------------
    // Slice Status
    // --------------------------

    data.slices.forEach(slice=>{

        const cell=document.getElementById("status-"+slice.name);

        if(slice.status==="Connected"){

            cell.innerHTML="<span class='connected'>Connected</span>";

        }

        else{

            cell.innerHTML="<span class='attack'>Under Attack</span>";

        }

    });

    // --------------------------
    // Attack Status
    // --------------------------

    const attackBox=document.getElementById("attackBox");

    if(data.attack.attack){

        attackBox.innerHTML=

        "<p class='attack'>Attack Running</p>"+

        "<p>Target Slice : <b>"+

        data.attack.target+

        "</b></p>"+

        "<p>Started : "+

        data.attack.timestamp+

        "</p>";

    }

    else{

        attackBox.innerHTML=

        "<p class='connected'>No Attack Running</p>";

    }

    // --------------------------
    // CPU Graph
    // --------------------------

    pushCPU(data.cpu);

    // --------------------------
    // QoS Graphs
    // --------------------------

    const embb=data.slices.find(s=>s.name==="eMBB");

    const urllc=data.slices.find(s=>s.name==="URLLC");

    const iot=data.slices.find(s=>s.name==="IoT");

    push(

        latencyChart,

        embb.latency,

        urllc.latency,

        iot.latency

    );

    push(

        throughputChart,

        embb.throughput,

        urllc.throughput,

        iot.throughput

    );

    push(

        packetChart,

        embb.packet_loss,

        urllc.packet_loss,

        iot.packet_loss

    );

    push(

        jitterChart,

        embb.jitter,

        urllc.jitter,

        iot.jitter

    );

    push(

        healthChart,

        embb.health,

        urllc.health,

        iot.health

    );

}

// ------------------------------------

updateDashboard();

setInterval(updateDashboard,1000);
