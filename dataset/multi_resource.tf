resource "aws_security_group" "bad_sg" {

  ingress {
    from_port = 22
    to_port = 22
    protocol = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

}

resource "aws_ebs_volume" "bad_volume" {

  availability_zone = "us-east-1a"
  size = 10
  encrypted = false

}