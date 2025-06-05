using UnityEngine;
using System.Net.Sockets;
using System.Text;
using System.Threading;

public class SocketMovement : MonoBehaviour
{
    private TcpClient client;
    private NetworkStream stream;
    private Thread receiveThread;

    private string latestCommand = "STAY CALM!!!";
    private readonly object commandLock = new();

    [Header("Movement Settings")]
    public float moveSpeed = 5f;
    public float turnSpeed = 90f;

    void Start()
    {
        ConnectToPython();
    }

    void ConnectToPython()
    {
        client = new TcpClient("127.0.0.1", 65432);
        stream = client.GetStream();

        receiveThread = new Thread(ReceiveData);
        receiveThread.IsBackground = true;
        receiveThread.Start();
    }

    void ReceiveData()
    {
        byte[] buffer = new byte[1024];
        StringBuilder data = new();

        while (true)
        {
            int bytes = stream.Read(buffer, 0, buffer.Length);
            data.Append(Encoding.UTF8.GetString(buffer, 0, bytes));

            string content = data.ToString();
            string[] commands = content.Split('\n');

            for (int i = 0; i < commands.Length - 1; i++)
            {
                string cmd = commands[i].Trim().ToLower();
                lock (commandLock)
                {
                    latestCommand = cmd;
                }
            }

            data.Clear();
            if (!content.EndsWith("\n"))
                data.Append(commands[^1]);
        }
    }

    void Update()
    {
        string command;
        lock (commandLock)
        {
            command = latestCommand;
        }

        switch (command)
        {
            case "forward":
                transform.position += transform.forward * moveSpeed * Time.deltaTime;
                break;
            case "backward":
                transform.position -= transform.forward * moveSpeed * Time.deltaTime;
                break;
            case "left":
                transform.Rotate(Vector3.up, -turnSpeed * Time.deltaTime);
                break;
            case "right":
                transform.Rotate(Vector3.up, turnSpeed * Time.deltaTime);
                break;
            case "STAY CALM!!!":
                break;
        }
    }

    void OnApplicationQuit()
    {
        receiveThread?.Abort();
        stream?.Close();
        client?.Close();
    }
}
